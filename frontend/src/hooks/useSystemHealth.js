import { useQuery } from '@tanstack/react-query';
import { systemApi } from '../lib/api/endpoints';

export const useSystemHealth = (options = {}) => {
  return useQuery({
    queryKey: ['systemHealth'],
    queryFn: systemApi.getHealth,
    refetchInterval: 1000,
    ...options,
  });
};
