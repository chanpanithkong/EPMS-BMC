"use client";

import { useEffect, useRef } from "react";

/**
 * HID Keyboard-Wedge Barcode / IMEI Scanner Hook (INT-01 / NFR-25).
 * Captures rapid (<50ms inter-key) bursts ending in Enter, preserving leading zeros.
 */
export function useBarcodeScanner(onScan: (code: string) => void, enabled = true) {
  const bufRef = useRef("");
  const lastTimeRef = useRef(0);
  const cbRef = useRef(onScan);
  cbRef.current = onScan;

  useEffect(() => {
    if (!enabled) return;
    const handler = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA")) {
        return;
      }
      const now = performance.now();
      if (now - lastTimeRef.current > 65) {
        bufRef.current = "";
      }
      lastTimeRef.current = now;

      if (e.key === "Enter") {
        const scanned = bufRef.current.trim();
        bufRef.current = "";
        if (scanned.length >= 6) {
          e.preventDefault();
          cbRef.current(scanned);
        }
        return;
      }
      if (e.key.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) {
        bufRef.current += e.key;
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [enabled]);
}
