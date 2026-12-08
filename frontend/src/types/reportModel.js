// =============================================
// TYPES: reportModel.js
// Object shape documentation for reports domain
// =============================================

/**
 * @typedef {'daily'|'weekly'|'emission'|'council'|'incident'|'custom'} ReportTemplateId
 */

/**
 * @typedef {Object} ReportTemplate
 * @property {ReportTemplateId} id
 * @property {string}           name
 * @property {string}           desc
 * @property {string}           tag
 * @property {string}           color   - Theme color key
 * @property {string}           icon    - Emoji icon
 */

/**
 * @typedef {'ready'|'generating'|'failed'} ReportStatus
 */

/**
 * @typedef {Object} Report
 * @property {string}       id
 * @property {string}       name
 * @property {string}       type        - Template type label
 * @property {string}       size        - File size string (e.g. '1.2 MB')
 * @property {Date}         generatedAt
 * @property {ReportStatus} status
 */

/**
 * @typedef {Object} SustainabilityMetrics
 * @property {number} co2Today          - Tonnes emitted today
 * @property {number} co2Target         - Daily CO₂ budget
 * @property {number} co2Avoided        - Tonnes prevented by AI
 * @property {string} noxLevel          - NOₓ qualitative level
 * @property {number} pm25              - PM2.5 in µg/m³
 * @property {string} pm25Grade         - Air quality grade
 * @property {number} treesEquivalent   - CO₂ offset in tree equivalents
 * @property {number} weeklyReduction   - % reduction vs monthly baseline
 */

/**
 * @typedef {Object} EmissionDataPoint
 * @property {string}  hour    - 'HH:MM'
 * @property {number}  co2     - CO₂ in tonnes
 * @property {number}  nox     - NOₓ in kg
 * @property {number}  pm25    - PM2.5 in µg/m³
 * @property {number}  avoided - CO₂ avoided in tonnes
 * @property {boolean} [current]
 */

export {}
