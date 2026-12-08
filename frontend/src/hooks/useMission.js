import { useQuery } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { missionApi } from '../lib/api/endpoints';

export const useMission = () => {
  const location = useLocation();
  // The Overview timeline consumes this too, so poll on both routes.
  const isActive = ['/decision', '/', '/overview'].includes(location.pathname);

  return useQuery({
    queryKey: ['mission'],
    queryFn: missionApi.getMissionState,
    refetchInterval: isActive ? 3000 : 15000,
  });
};
