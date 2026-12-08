export const trackPage = (pageName) => {
  console.debug(`[Analytics] Page View: ${pageName}`);
};

export const trackMission = (missionId, action) => {
  console.debug(`[Analytics] Mission ${action}: ${missionId}`);
};

export const trackReport = (reportType) => {
  console.debug(`[Analytics] Report Generated: ${reportType}`);
};
