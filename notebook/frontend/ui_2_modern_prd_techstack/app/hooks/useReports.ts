"use client";

import { useState, useEffect } from 'react';
import { Report } from '@/types';

export function useReports() {
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/reports')
      .then(res => {
        if (!res.ok) {
          throw new Error(`Failed to load reports: ${res.statusText}`);
        }
        return res.json();
      })
      .then(data => {
        setReports(data.reports);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return { reports, loading, error };
}

