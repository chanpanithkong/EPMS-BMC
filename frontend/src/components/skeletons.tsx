import React from "react";

export function PageSkeleton() {
  return (
    <div className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div className="space-y-2">
          <div className="h-7 w-56 rounded-lg skeleton-shimmer" />
          <div className="h-4 w-80 rounded-md skeleton-shimmer" />
        </div>
        <div className="flex gap-2">
          <div className="h-9 w-28 rounded-lg skeleton-shimmer" />
          <div className="h-9 w-28 rounded-lg skeleton-shimmer" />
        </div>
      </div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[1, 2, 3, 4].map((k) => (
          <div key={k} className="h-28 rounded-2xl border border-border bg-card p-4 space-y-3">
            <div className="h-4 w-24 rounded skeleton-shimmer" />
            <div className="h-8 w-32 rounded skeleton-shimmer" />
            <div className="h-3 w-20 rounded skeleton-shimmer" />
          </div>
        ))}
      </div>
      <div className="h-72 rounded-2xl border border-border bg-card p-5 space-y-3">
        <div className="h-5 w-44 rounded skeleton-shimmer" />
        <div className="h-52 w-full rounded-xl skeleton-shimmer" />
      </div>
    </div>
  );
}

export function TableSkeleton({ rows = 6 }: { rows?: number }) {
  return (
    <div className="space-y-2 p-4">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-10 w-full rounded-lg skeleton-shimmer" />
      ))}
    </div>
  );
}
