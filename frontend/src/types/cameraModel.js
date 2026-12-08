// =============================================
// TYPES: cameraModel.js
// Object shape documentation for camera domain
// =============================================

/**
 * @typedef {'online'|'offline'|'degraded'} CameraStatus
 */

/**
 * @typedef {'detecting'|'idle'|'offline'} AIStatus
 */

/**
 * @typedef {Object} CameraFeed
 * @property {string}       id
 * @property {string}       name
 * @property {string}       zone            - Administrative zone label
 * @property {string}       subzone         - Sub-area name
 * @property {CameraStatus} status
 * @property {AIStatus}     aiStatus
 * @property {number}       vehicleCount    - Vehicles/min detected
 * @property {number}       lat
 * @property {number}       lng
 * @property {boolean}      anomaly         - Whether anomaly is active
 * @property {string|null}  anomalyType     - Type key or null
 * @property {number}       anomalyConfidence - 0–100
 * @property {string}       resolution      - '4K' | '1080p' | '720p'
 * @property {number}       fps             - Frames per second
 */

/**
 * @typedef {Object} AnomalyType
 * @property {string} label
 * @property {string} color     - Hex color
 * @property {string} severity  - 'critical'|'high'|'medium'
 */

/**
 * @typedef {Object} CameraStats
 * @property {number} total
 * @property {number} online
 * @property {number} offline
 * @property {number} detecting
 * @property {number} anomalies
 */

export {}
