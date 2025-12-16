"use client";

import { useState, useEffect } from 'react';
import { ProjectContext } from '@/types';

export function useProjectData() {
  const [project, setProject] = useState<ProjectContext | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/api/project')
      .then(res => {
        if (!res.ok) {
          throw new Error(`Failed to load project: ${res.statusText}`);
        }
        return res.json();
      })
      .then(data => {
        setProject(data.project);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  return { project, loading, error };
}

