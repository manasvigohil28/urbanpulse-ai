import { useQuery } from '@tanstack/react-query';
import { useLocation } from 'react-router-dom';
import { dashboardApi } from '../lib/api/endpoints';

export const useDashboard = () => {
  const location = useLocation();
  const isActive = location.pathname === '/' || location.pathname === '/overview';

  return useQuery({
    queryKey: ['dashboard'],
    queryFn: dashboardApi.getOverview,
    refetchInterval: isActive ? 2000 : false,
  });
};
