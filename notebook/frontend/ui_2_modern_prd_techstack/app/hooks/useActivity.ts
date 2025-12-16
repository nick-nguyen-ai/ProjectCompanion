"use client";

import { useState, useEffect } from 'react';
import { ActivityItem } from '@/types';

export function useActivity() {
  const [activities, setActivities] = useState<ActivityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/activity')
      .then(res => {
        if (!res.ok) {
          throw new Error(`Failed to load activity: ${res.statusText}`);
        }
        return res.json();
      })
      .then(data => {
        setActivities(data.activities);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return { activities, loading, error };
}

