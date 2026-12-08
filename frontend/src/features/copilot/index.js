import { useState, useEffect } from 'react'
import { useCopilotHistory, useCopilotSendMessage } from '../../hooks/useCopilot'

// =============================================
// FEATURE: copilot
// Chat state management for AI Copilot
// =============================================

export function useCopilot() {
  const [messages, setMessages]   = useState([])
  const [input, setInput]         = useState('')
  const [isThinking, setIsThinking] = useState(false)
  const [error, setError]         = useState(null)
  
  const { data: history, isSuccess: isLoaded } = useCopilotHistory()
  const { mutateAsync: sendMsgMutation } = useCopilotSendMessage()

  // Load conversation history (initialize once)
  useEffect(() => {
    if (isLoaded && history && messages.length === 0) {
      setMessages(history)
    }
  }, [isLoaded, history])

  const loadHistory = async () => {
    // History is auto-loaded by useCopilotHistory now
  }

  // Send a message
  const sendMessage = async (text = input) => {
    const trimmed = text.trim()
    if (!trimmed || isThinking) return

    const userMsg = {
      id:        `msg-${Date.now()}`,
      role:      'user',
      content:   trimmed,
      timestamp: new Date(),
    }

    setMessages(prev => [...prev, userMsg])
    setInput('')
    setIsThinking(true)
    setError(null)

    try {
      const responseData = await sendMsgMutation(trimmed)
      // If the backend returns a single message object, append it.
      // If it returns a list of history, update the state.
      // Assuming it returns the AI's response message object.
      setMessages(prev => [...prev, responseData.response || responseData])
    } catch (err) {
      setError('AI response failed. Please try again.')
    } finally {
      setIsThinking(false)
    }
  }

  const clearHistory = () => setMessages([])

  return {
    messages, input, setInput,
    isThinking, error, isLoaded,
    loadHistory, sendMessage, clearHistory,
  }
}
