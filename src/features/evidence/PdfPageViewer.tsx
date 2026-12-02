import { useEffect, useRef, useState } from "react";
import * as pdfjsLib from "pdfjs-dist";
import pdfWorkerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";

pdfjsLib.GlobalWorkerOptions.workerSrc = pdfWorkerUrl;

export function PdfPageViewer({
  blob,
  page,
  excerpt,
}: {
  blob: Blob;
  page: number;
  excerpt: string;
}) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [status, setStatus] = useState<"loading" | "rendered" | "fallback">(
    "loading"
  );
  const [pageText, setPageText] = useState<string>("");

  useEffect(() => {
    let cancelled = false;
    setStatus("loading");
    setPageText("");

    async function renderPdf() {
      try {
        const buffer = await blob.arrayBuffer();
        const loadingTask = pdfjsLib.getDocument({ data: buffer });
        const pdfDoc = await loadingTask.promise;
        if (cancelled) return;

        const targetPageNum = Math.min(Math.max(1, page), pdfDoc.numPages);
        const pdfPage = await pdfDoc.getPage(targetPageNum);
        if (cancelled) return;

        const textContent = await pdfPage.getTextContent();
        const extracted = textContent.items
          .map((item) => ("str" in item ? item.str : ""))
          .join(" ")
          .replace(/\s+/g, " ")
          .trim();
        if (!cancelled) {
          setPageText(extracted);
        }

        const canvas = canvasRef.current;
        if (!canvas) {
          if (!cancelled) setStatus("fallback");
          return;
        }
        const ctx = canvas.getContext("2d");
        if (!ctx) {
          if (!cancelled) setStatus("fallback");
          return;
        }

        const viewport = pdfPage.getViewport({ scale: 1.35 });
        canvas.height = viewport.height;
        canvas.width = viewport.width;

        await pdfPage.render({
          canvasContext: ctx,
          viewport,
        }).promise;

        if (!cancelled) {
          setStatus("rendered");
        }
      } catch {
        if (!cancelled) {
          setStatus("fallback");
        }
      }
    }

    void renderPdf();
    return () => {
      cancelled = true;
    };
  }, [blob, page]);

  return (
    <div className="space-y-3">
      <div className="rounded-control border border-amber-border bg-amber-tint p-3">
        <p className="text-xs font-medium uppercase tracking-wide text-amber">
          Cited excerpt · Page <span className="font-mono-num">{page}</span>
        </p>
        <p className="mt-1 text-sm text-charcoal">{excerpt}</p>
      </div>

      {status === "loading" && (
        <p className="text-xs text-muted">Rendering PDF page {page}...</p>
      )}

      <div
        className={
          status === "rendered"
            ? "overflow-auto rounded-control border border-border bg-surface p-2"
            : "hidden"
        }
      >
        <canvas ref={canvasRef} className="max-w-full h-auto mx-auto" />
      </div>

      {status === "fallback" && (
        <div className="rounded-control border border-border bg-ivory p-3 text-xs text-muted space-y-1.5">
          <p className="font-medium text-charcoal">
            PDF page {page} text preview
          </p>
          <p className="leading-relaxed">
            {pageText || excerpt}
          </p>
        </div>
      )}
    </div>
  );
}
