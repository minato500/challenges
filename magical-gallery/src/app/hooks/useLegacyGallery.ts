import { useState, useCallback } from "react";

export function useLegacyGallery() {
  const [downloadState, setDownloadState] = useState<{ id: string | null; query: any }>({ 
    id: null, 
    query: "" 
  });

  const triggerLegacyDownload = useCallback(async (id: string, metadata: any) => {
    setDownloadState({ id, query: metadata });
    
    try {
      const response = await fetch('/api/asset-process', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
           id, 
           params: { ctx: metadata.ctx } 
        })
      });
      return await response.json();
    } catch (e) {
      return { status: "offline" };
    }
  }, []);

  return { triggerLegacyDownload, downloadState };
}
