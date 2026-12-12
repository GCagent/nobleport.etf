import { NextResponse } from 'next/server';
import { conductScore } from '@/lib/orchestras/api';

export const dynamic = 'force-dynamic';

export async function POST(
  _req: Request,
  { params }: { params: Promise<{ scoreId: string }> },
) {
  const { scoreId } = await params;
  try {
    const performance = await conductScore(scoreId);
    return NextResponse.json(performance);
  } catch {
    return NextResponse.json(
      { error: `Unknown score '${scoreId}'` },
      { status: 404 },
    );
  }
}
