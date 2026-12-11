import Stripe from 'stripe';
import { Router, Request, Response, raw } from 'express';
import pool from '../db';

const router = Router();

interface StripeWebhookBody {
  type: string;
  data?: {
    object?: {
      id?: string;
      metadata?: {
        proposal_id?: string;
        deposit_id?: string;
      };
      amount_received?: number;
      status?: string;
    };
  };
  proposal_id?: string;
  status?: string;
}

router.post('/api/webhooks/stripe', raw({ type: 'application/json', limit: '1mb' }), async (req: Request, res: Response) => {
  const secret = process.env.STRIPE_WEBHOOK_SECRET?.trim();
  if (!secret) {
    res.status(503).json({ error: 'Webhook verification is not configured' });
    return;
  }
  const signature = req.get('stripe-signature');
  if (!signature || !Buffer.isBuffer(req.body)) {
    res.status(400).json({ error: 'Missing signature or raw JSON body' });
    return;
  }

  let body: StripeWebhookBody;
  try {
    body = Stripe.webhooks.constructEvent(req.body, signature, secret) as unknown as StripeWebhookBody;
  } catch {
    res.status(400).json({ error: 'Invalid webhook signature or payload' });
    return;
  }

  if (!body?.type) {
    res.status(400).json({ error: 'Missing event type' });
    return;
  }

  try {
    switch (body.type) {
      case 'checkout.session.completed':
      case 'payment_intent.succeeded': {
        const proposalId =
          body.data?.object?.metadata?.proposal_id ?? body.proposal_id;
        const depositId = body.data?.object?.metadata?.deposit_id;

        if (!proposalId) {
          res.status(400).json({ error: 'Missing proposal_id in metadata' });
          return;
        }

        if (depositId) {
          await pool.query(
            `UPDATE deposits SET status = 'paid', paid_at = NOW(), updated_at = NOW()
             WHERE id = $1`,
            [depositId],
          );
        }

        await pool.query(
          `UPDATE proposals SET deposit_paid = TRUE, status = 'deposit_received', updated_at = NOW()
           WHERE id = $1`,
          [proposalId],
        );
        await pool.query(
          `UPDATE leads SET status = 'deposit_received', updated_at = NOW()
           WHERE proposal_id = $1`,
          [proposalId],
        );

        await pool.query(
          `INSERT INTO webhook_events (event_type, proposal_id, payload, processed_at)
           VALUES ($1, $2, $3, NOW())`,
          [body.type, proposalId, JSON.stringify(body)],
        );

        res.json({ received: true, proposal_id: proposalId });
        break;
      }

      default:
        await pool.query(
          `INSERT INTO webhook_events (event_type, payload, processed_at)
           VALUES ($1, $2, NOW())`,
          [body.type, JSON.stringify(body)],
        );
        res.json({ received: true, ignored: true });
    }
  } catch (err) {
    console.error('Webhook processing error:', err);
    res.status(500).json({ error: 'Webhook processing failed' });
  }
});

export default router;
