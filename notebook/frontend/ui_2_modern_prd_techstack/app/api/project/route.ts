import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { ProjectContext } from '@/types';

export async function GET() {
  try {
    // Resolve path: notebook/frontend/ui_2_modern_prd_techstack -> project root
    // process.cwd() is notebook/frontend/ui_2_modern_prd_techstack
    // Need to go up 3 levels: .. -> frontend, .. -> notebook, .. -> project root
    const projectRoot = path.resolve(process.cwd(), '../../..');
    const ledgerPath = path.join(projectRoot, '.agent_core', 'context_ledger.json');
    
    if (!fs.existsSync(ledgerPath)) {
      return NextResponse.json(
        { error: 'Context ledger not found' },
        { status: 404 }
      );
    }

    const ledgerContent = fs.readFileSync(ledgerPath, 'utf-8');
    const context: ProjectContext = JSON.parse(ledgerContent);

    return NextResponse.json({ project: context });
  } catch (error: any) {
    console.error('Error loading project context:', error);
    return NextResponse.json(
      { error: 'Failed to load project context', details: error.message },
      { status: 500 }
    );
  }
}

