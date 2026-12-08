import React from 'react';

export const Skeleton = ({ className = '', style = {} }) => {
  return (
    <div 
      className={`animate-pulse bg-gray-700/50 rounded ${className}`} 
      style={style}
    >
      &nbsp;
    </div>
  );
};
