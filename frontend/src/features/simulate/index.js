import { useState } from 'react'
import { simulationService } from '@services/simulation'

// =============================================
// FEATURE: simulate
// Wizard state + simulation execution
// =============================================

export function useSimulation() {
  const [step, setStep]                     = useState(0)
  const [selectedType, setSelectedType]     = useState(null)
  const [params, setParams]                 = useState({})
  const [aiConfig, setAIConfig]             = useState({ aggressiveness: 7, confidenceThreshold: 85 })
  const [isRunning, setIsRunning]           = useState(false)
  const [results, setResults]               = useState(null)
  const [savedScenarios, setSavedScenarios] = useState([])
  const [error, setError]                   = useState(null)

  // Load saved scenarios on mount
  useState(() => {
    simulationService.getSavedScenarios().then(setSavedScenarios).catch(() => {})
  })

  const nextStep = () => setStep(s => Math.min(3, s + 1))
  const prevStep = () => setStep(s => Math.max(0, s - 1))

  const runSimulation = async () => {
    setIsRunning(true)
    setError(null)
    try {
      const res = await simulationService.runSimulation({ ...params, aiConfig })
      setResults(res)
    } catch (err) {
      setError(err.message)
    } finally {
      setIsRunning(false)
    }
  }

  const reset = () => {
    setStep(0)
    setSelectedType(null)
    setParams({})
    setResults(null)
    setError(null)
  }

  return {
    step, nextStep, prevStep,
    selectedType, setSelectedType,
    params, setParams,
    aiConfig, setAIConfig,
    isRunning, results, error,
    savedScenarios,
    runSimulation, reset,
  }
}
