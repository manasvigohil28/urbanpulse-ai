import { useQuery, useMutation } from '@tanstack/react-query';
import { reportsApi } from '../lib/api/endpoints';

export const useReports = () => {
  return useQuery({
    queryKey: ['reports'],
    queryFn: reportsApi.getReportsData,
  });
};

export const useGenerateReport = () => {
  return useMutation({
    mutationFn: (type) => reportsApi.generateReport(type),
  });
};
