import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

export async function GET(
  request: Request,
  { params }: { params: { id: string } }
) {
  try {
    const projectRoot = path.resolve(process.cwd(), '../../..');
    const reportsPath = path.join(projectRoot, 'knowledge', 'reports');
    
    // Decode the ID (it might have spaces or special chars)
    const reportId = decodeURIComponent(params.id);
    
    // Try to find the file - it could be .md or .json
    const possibleFiles = [
      `${reportId}.md`,
      `${reportId}.json`,
      reportId // In case the ID already includes extension
    ];
    
    let filePath: string | null = null;
    let fileContent: string | null = null;
    let contentType = 'text/markdown';
    
    for (const fileName of possibleFiles) {
      const testPath = path.join(reportsPath, fileName);
      if (fs.existsSync(testPath)) {
        filePath = testPath;
        break;
      }
    }
    
    // If not found, try to find by partial match (for IDs like "mvr_ChatEval_20251213")
    if (!filePath) {
      const files = fs.readdirSync(reportsPath);
      const matchingFile = files.find(f => 
        f.replace(/\.(md|json)$/, '') === reportId ||
        f.includes(reportId)
      );
      
      if (matchingFile) {
        filePath = path.join(reportsPath, matchingFile);
      }
    }
    
    if (!filePath || !fs.existsSync(filePath)) {
      return NextResponse.json(
        { error: 'Report not found' },
        { status: 404 }
      );
    }
    
    // Read file content
    fileContent = fs.readFileSync(filePath, 'utf-8');
    
    // Determine content type
    if (filePath.endsWith('.json')) {
      contentType = 'application/json';
    } else if (filePath.endsWith('.md')) {
      contentType = 'text/markdown';
    }
    
    // Return file content with appropriate headers
    return new NextResponse(fileContent, {
      headers: {
        'Content-Type': contentType,
        'Content-Disposition': `attachment; filename="${path.basename(filePath)}"`,
      },
    });
  } catch (error: any) {
    console.error('Error loading report:', error);
    return NextResponse.json(
      { error: 'Failed to load report', details: error.message },
      { status: 500 }
    );
  }
}

