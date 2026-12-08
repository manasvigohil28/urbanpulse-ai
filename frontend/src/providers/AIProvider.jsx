import React, { createContext, useContext, useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { systemApi } from '../lib/api/endpoints';

const AIContext = createContext();

export const AIProvider = ({ children }) => {
  const [isOffline, setIsOffline] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);

  const { data: healthData, isError, error, isSuccess, dataUpdatedAt } = useQuery({
    queryKey: ['systemHealth'],
    queryFn: systemApi.getHealth,
    refetchInterval: 2000, // Poll every 2 seconds
    retry: false, // Don't retry blindly so we can trigger offline mode instantly
  });

  useEffect(() => {
    if (isError) {
      setIsOffline(true);
    }
    if (isSuccess && healthData) {
      setIsOffline(false);
      setLastUpdate(new Date());
    }
  }, [isError, isSuccess, healthData]);

  // dataUpdatedAt is React Query's own timestamp for the last successful fetch.
  // It advances even when the payload is byte-identical to the previous poll,
  // which setLastUpdate(new Date()) above does not -- the effect only re-runs
  // when `healthData` changes identity, so an unchanged response would leave the
  // "updated Ns ago" counter stuck while the backend was perfectly healthy.

  const value = {
    systemHealth: healthData || null,
    isOffline,
    lastUpdate,
    dataUpdatedAt,
    // Extracting some convenient top-level metrics
    isAiRunning: healthData?.ai_engine === 'RUNNING',
    aiVersion: healthData?.version || 'Unknown',
  };

  return (
    <AIContext.Provider value={value}>
      {children}
    </AIContext.Provider>
  );
};

export const useAIContext = () => useContext(AIContext);
