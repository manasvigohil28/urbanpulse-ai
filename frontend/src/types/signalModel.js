// =============================================
// TYPES: signalModel.js
// Object shape documentation for signal domain
// =============================================

/**
 * @typedef {'ai'|'manual'|'override'|'fault'} SignalMode
 */

/**
 * @typedef {Object} SignalRecommendation
 * @property {string}  id
 * @property {string}  intersection
 * @property {string}  action          - What change to make
 * @property {string}  impact          - Expected impact description
 * @property {string}  timeSaved       - Avg delay reduction
 * @property {'pending'|'applied'|'rejected'} status
 * @property {number}  confidence      - AI confidence 0–100
 */

/**
 * @typedef {Object} Signal
 * @property {string}      id
 * @property {string}      intersectionId
 * @property {string}      name
 * @property {SignalMode}  mode
 * @property {number}      currentPhase   - Phase index
 * @property {number}      phaseRemaining - Seconds remaining in phase
 * @property {number}      lat
 * @property {number}      lng
 * @property {boolean}     fault          - Hardware fault active
 * @property {string}      zone
 */

/**
 * @typedef {Object} GreenCorridor
 * @property {string}   id
 * @property {string}   name
 * @property {string[]} signalIds       - Ordered list of signal IDs
 * @property {boolean}  active
 * @property {string}   activatedAt
 * @property {string}   purpose         - 'emergency' | 'vip' | 'scheduled'
 */

export {}
