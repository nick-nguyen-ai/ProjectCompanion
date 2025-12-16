"use client";

import { useState, useEffect } from 'react';
import { Issue, IssueStats } from '@/types';

export function useIssues() {
  const [issues, setIssues] = useState<Issue[]>([]);
  const [stats, setStats] = useState<IssueStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/issues')
      .then(res => {
        if (!res.ok) {
          throw new Error(`Failed to load issues: ${res.statusText}`);
        }
        return res.json();
      })
      .then(data => {
        setIssues(data.issues);
        setStats(data.stats);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return { issues, stats, loading, error };
}

