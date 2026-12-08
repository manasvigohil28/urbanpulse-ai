// =============================================
// TYPES: trafficModel.js
// Object shape documentation for traffic domain
// No runtime logic — pure documentation
// =============================================

/**
 * @typedef {Object} TrafficZone
 * @property {string}  id          - Unique zone identifier (e.g. 'tz-1')
 * @property {number}  lat         - Latitude
 * @property {number}  lng         - Longitude
 * @property {number}  density     - Normalised 0–1 density value
 * @property {string}  name        - Human-readable zone name
 * @property {string}  zone        - Administrative zone label
 */

/**
 * @typedef {'A'|'B'|'C'|'D'|'E'|'F'} LOSGrade
 * Level of Service grade
 */

/**
 * @typedef {Object} Intersection
 * @property {number}    rank    - Congestion rank (1 = worst)
 * @property {string}    name    - Intersection name
 * @property {string}    zone    - Administrative zone
 * @property {LOSGrade}  los     - Current LOS grade
 * @property {string}    delay   - Avg delay string (e.g. '18.4 min')
 * @property {boolean}   ai      - Whether AI is controlling signals
 * @property {number}    lat
 * @property {number}    lng
 */

/**
 * @typedef {Object} TrafficVolumePoint
 * @property {string}   time     - HH:MM format
 * @property {number}   vehicles - Live vehicle count
 * @property {number}   baseline - Historical average
 * @property {boolean}  [current]- Whether this is the current time slot
 */

/**
 * @typedef {Object} CongestionPrediction
 * @property {string}   id
 * @property {string}   zone
 * @property {LOSGrade} currentLOS
 * @property {LOSGrade} predictedLOS
 * @property {string}   horizon        - '15 min' | '30 min' | '60 min'
 * @property {number}   confidence     - 0–100
 * @property {string}   severity       - 'critical'|'high'|'medium'|'low'
 * @property {number}   lat
 * @property {number}   lng
 */

/**
 * @typedef {Object} LOSDistribution
 * @property {LOSGrade} grade
 * @property {string}   label
 * @property {number}   count
 * @property {string}   color       - Hex color
 * @property {number}   percentage  - 0–100
 */

export {}
