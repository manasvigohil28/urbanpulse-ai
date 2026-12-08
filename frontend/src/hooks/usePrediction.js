import { useQuery } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { predictApi } from '../lib/api/endpoints';

export const usePrediction = () => {
  const location = useLocation();
  const isActive = location.pathname === '/predict';

  return useQuery({
    queryKey: ['prediction'],
    queryFn: predictApi.getPredictData,
    refetchInterval: isActive ? 5000 : false,
  });
};
