import React from 'react';

// Stub for Role-Based Access Control (Admin, Operator, Viewer, Traffic Police).
// Currently always allows access for hackathon purposes.
export const ProtectedRoute = ({ children, requiredRole }) => {
  const isAuthorized = true; // TODO: Implement actual auth logic
  
  if (!isAuthorized) {
    return <div className="p-8 text-red-500">Access Denied</div>;
  }

  return children;
};
