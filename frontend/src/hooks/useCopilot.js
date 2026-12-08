import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { copilotApi } from '../lib/api/endpoints';

export const useCopilotHistory = () => {
  return useQuery({
    queryKey: ['copilotHistory'],
    queryFn: copilotApi.getHistory,
    refetchInterval: 5000,
  });
};

export const useCopilotSendMessage = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (message) => copilotApi.sendMessage(message),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['copilotHistory'] });
    },
  });
};
