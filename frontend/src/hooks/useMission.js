import { useQuery } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { missionApi } from '../lib/api/endpoints';

export const useMission = () => {
  const location = useLocation();
  const isActive = location.pathname === '/decision';

  return useQuery({
    queryKey: ['mission'],
    queryFn: missionApi.getMissionState,
    refetchInterval: isActive ? 3000 : false,
  });
};
