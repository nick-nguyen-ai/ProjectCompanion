import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { ActivityItem, SyncOperation } from '@/types';

export async function GET() {
  try {
    const projectRoot = path.resolve(process.cwd(), '../../..');
    const syncPath = path.join(projectRoot, 'data_ingest', 'sync_summary.json');
    const activityItems: ActivityItem[] = [];

    // Load sync summary
    if (fs.existsSync(syncPath)) {
      const syncContent = fs.readFileSync(syncPath, 'utf-8');
      const syncData = JSON.parse(syncContent);
      
      // Convert sync operations to activity items
      if (syncData.sync_operations) {
        syncData.sync_operations.forEach((sync: SyncOperation) => {
          activityItems.push({
            id: sync.sync_id,
            type: 'sync',
            title: sync.description,
            description: `Synced ${sync.tasks_synced} tasks and ${sync.issues_synced} issues`,
            timestamp: sync.timestamp,
            author: sync.initiated_by,
            metadata: {
              tasks_updated: sync.tasks_updated?.length || 0,
              issues_updated: sync.issues_updated?.length || 0,
              metrics: sync.metrics
            }
          });
        });
      }
    }

    // Load team logs (simplified - just get recent log files)
    const teamLogsPath = path.join(projectRoot, 'team_logs');
    if (fs.existsSync(teamLogsPath)) {
      const roles = ['manager', 'engineer', 'validator'];
      
      roles.forEach(role => {
        const rolePath = path.join(teamLogsPath, role);
        if (fs.existsSync(rolePath)) {
          const files = fs.readdirSync(rolePath)
            .filter(f => f.endsWith('.md'))
            .sort()
            .reverse()
            .slice(0, 3); // Get 3 most recent
          
          files.forEach(file => {
            const filePath = path.join(rolePath, file);
            const content = fs.readFileSync(filePath, 'utf-8');
            const dateMatch = file.match(/(\d{8})/);
            const date = dateMatch ? dateMatch[1] : file.replace('_log.md', '');
            
            // Extract first line as title
            const firstLine = content.split('\n')[0] || 'Daily log';
            const title = firstLine.replace(/^#+\s*/, '').substring(0, 60);
            
            activityItems.push({
              id: `${role}-${file}`,
              type: 'task',
              title: `${role.charAt(0).toUpperCase() + role.slice(1)} Log: ${title}`,
              description: `Daily activity log from ${date}`,
              timestamp: date ? `${date.substring(0,4)}-${date.substring(4,6)}-${date.substring(6,8)}T00:00:00Z` : new Date().toISOString(),
              author: role,
              metadata: { role, file }
            });
          });
        }
      });
    }

    // Sort by timestamp (most recent first)
    activityItems.sort((a, b) => 
      new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
    );

    return NextResponse.json({ activities: activityItems.slice(0, 20) }); // Return top 20
  } catch (error: any) {
    console.error('Error loading activity:', error);
    return NextResponse.json(
      { error: 'Failed to load activity', details: error.message },
      { status: 500 }
    );
  }
}

