import { useQuery } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { observeApi } from '../lib/api/endpoints';

export const useObserve = () => {
  const location = useLocation();
  const isActive = location.pathname === '/observe';

  return useQuery({
    queryKey: ['observe'],
    queryFn: observeApi.getObserveData,
    refetchInterval: isActive ? 1000 : false,
  });
};
