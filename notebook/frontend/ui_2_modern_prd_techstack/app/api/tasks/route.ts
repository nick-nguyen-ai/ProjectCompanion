import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { parse } from 'csv-parse/sync';
import { Task } from '@/types';

export async function GET() {
  try {
    // Resolve path to data_ingest folder
    const projectRoot = path.resolve(process.cwd(), '../../..');
    const csvPath = path.join(projectRoot, 'data_ingest', 'Master_Schedule.csv');
    
    if (!fs.existsSync(csvPath)) {
      return NextResponse.json(
        { error: 'Master schedule file not found' },
        { status: 404 }
      );
    }

    const csvContent = fs.readFileSync(csvPath, 'utf-8');
    const records = parse(csvContent, {
      columns: true,
      skip_empty_lines: true,
      cast: (value, context) => {
        // Convert Progress_Percent to number
        if (context.column === 'Progress_Percent') {
          return value ? parseInt(value, 10) : 0;
        }
        // Convert Estimated_Hours and Actual_Hours to numbers
        if (context.column === 'Estimated_Hours' || context.column === 'Actual_Hours') {
          return value ? parseFloat(value) : undefined;
        }
        return value;
      }
    }) as Task[];

    // Calculate stats
    const stats = {
      total: records.length,
      completed: records.filter(t => t.Status === 'completed').length,
      in_progress: records.filter(t => t.Status === 'in_progress').length,
      pending: records.filter(t => t.Status === 'pending' || !t.Status).length,
      completion_percentage: Math.round(
        (records.filter(t => t.Status === 'completed').length / records.length) * 100
      )
    };

    return NextResponse.json({ tasks: records, stats });
  } catch (error: any) {
    console.error('Error loading tasks:', error);
    return NextResponse.json(
      { error: 'Failed to load tasks', details: error.message },
      { status: 500 }
    );
  }
}

