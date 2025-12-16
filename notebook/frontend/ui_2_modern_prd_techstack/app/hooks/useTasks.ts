"use client";

import { useState, useEffect } from 'react';
import { Task, TaskStats } from '@/types';

export function useTasks() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [stats, setStats] = useState<TaskStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/tasks')
      .then(res => {
        if (!res.ok) {
          throw new Error(`Failed to load tasks: ${res.statusText}`);
        }
        return res.json();
      })
      .then(data => {
        setTasks(data.tasks);
        setStats(data.stats);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return { tasks, stats, loading, error };
}

