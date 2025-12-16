import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { parse } from 'csv-parse/sync';
import { Issue } from '@/types';

export async function GET() {
  try {
    // Resolve path to data_ingest folder
    const projectRoot = path.resolve(process.cwd(), '../../..');
    const csvPath = path.join(projectRoot, 'data_ingest', 'Issue_Log.csv');
    
    if (!fs.existsSync(csvPath)) {
      return NextResponse.json(
        { error: 'Issue log file not found' },
        { status: 404 }
      );
    }

    const csvContent = fs.readFileSync(csvPath, 'utf-8');
    const records = parse(csvContent, {
      columns: true,
      skip_empty_lines: true
    }) as Issue[];

    // Calculate stats
    const stats = {
      total: records.length,
      open: records.filter(i => i.Status === 'Open').length,
      closed: records.filter(i => i.Status === 'Closed').length,
      high_severity: records.filter(i => i.Severity === 'High').length,
      by_category: records.reduce((acc, issue) => {
        acc[issue.Category] = (acc[issue.Category] || 0) + 1;
        return acc;
      }, {} as Record<string, number>)
    };

    return NextResponse.json({ issues: records, stats });
  } catch (error: any) {
    console.error('Error loading issues:', error);
    return NextResponse.json(
      { error: 'Failed to load issues', details: error.message },
      { status: 500 }
    );
  }
}

