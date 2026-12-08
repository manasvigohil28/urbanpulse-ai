import { useQuery } from '@tanstack/react-query';
import { optimizeApi } from '../lib/api/endpoints';

export const useOptimization = () => {
  return useQuery({
    queryKey: ['optimization'],
    queryFn: optimizeApi.getOptimizeData,
    refetchInterval: 5000,
  });
};
