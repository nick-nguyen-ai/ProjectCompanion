import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { Report } from '@/types';

export async function GET() {
  try {
    const projectRoot = path.resolve(process.cwd(), '../../..');
    const reportsPath = path.join(projectRoot, 'knowledge', 'reports');
    const reports: Report[] = [];

    if (!fs.existsSync(reportsPath)) {
      return NextResponse.json({ reports: [] });
    }

    // Scan for report files
    const files = fs.readdirSync(reportsPath);
    
    files.forEach(file => {
      const filePath = path.join(reportsPath, file);
      const stats = fs.statSync(filePath);
      
      if (stats.isFile() && (file.endsWith('.md') || file.endsWith('.json'))) {
        let type: Report['type'] = 'validation_summary';
        let status: Report['status'] = 'finalized';
        
        if (file.includes('mvr')) type = 'mvr';
        else if (file.includes('slides')) type = 'slides';
        else if (file.includes('dcr')) type = 'dcr';
        
        // Extract date from filename if present
        const dateMatch = file.match(/(\d{8})/);
        const dateStr = dateMatch ? dateMatch[1] : null;
        const created_at = dateStr 
          ? `${dateStr.substring(0,4)}-${dateStr.substring(4,6)}-${dateStr.substring(6,8)}T00:00:00Z`
          : stats.birthtime.toISOString();

        reports.push({
          id: file.replace(/\.(md|json)$/, ''),
          name: file.replace(/\.(md|json)$/, '').replace(/_/g, ' '),
          type,
          status,
          created_at,
          updated_at: stats.mtime.toISOString(),
          file_path: `knowledge/reports/${file}`,
          metadata: {
            size: stats.size,
            extension: file.split('.').pop()
          }
        });
      }
    });

    // Sort by date (most recent first)
    reports.sort((a, b) => 
      new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    );

    return NextResponse.json({ reports });
  } catch (error: any) {
    console.error('Error loading reports:', error);
    return NextResponse.json(
      { error: 'Failed to load reports', details: error.message },
      { status: 500 }
    );
  }
}

