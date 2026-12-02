import { useEffect, useState } from "react";
import { cn } from "@/lib/cn";

function parseCsvRows(text: string): Array<Array<string>> {
  const rows: Array<Array<string>> = [];
  let currentRow: Array<string> = [];
  let currentCell = "";
  let inQuotes = false;

  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i];
    if (ch === '"') {
      if (inQuotes && text[i + 1] === '"') {
        currentCell += '"';
        i += 1;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (ch === "," && !inQuotes) {
      currentRow.push(currentCell);
      currentCell = "";
    } else if ((ch === "\n" || ch === "\r") && !inQuotes) {
      if (ch === "\r" && text[i + 1] === "\n") {
        i += 1;
      }
      currentRow.push(currentCell);
      if (currentRow.some((cell) => cell.length > 0)) {
        rows.push(currentRow);
      }
      currentRow = [];
      currentCell = "";
    } else {
      currentCell += ch ?? "";
    }
  }
  if (currentCell.length > 0 || currentRow.length > 0) {
    currentRow.push(currentCell);
    rows.push(currentRow);
  }
  return rows;
}

export function CsvTableViewer({
  blob,
  row,
  column,
  excerpt,
}: {
  blob: Blob;
  row: number;
  column: string;
  excerpt: string;
}) {
  const [rows, setRows] = useState<Array<Array<string>>>([]);

  useEffect(() => {
    let active = true;
    void blob.text().then((text) => {
      if (active) {
        setRows(parseCsvRows(text));
      }
    });
    return () => {
      active = false;
    };
  }, [blob]);

  const headerRow = rows[0] ?? [];
  const targetColIndex = headerRow.findIndex(
    (col) => col.trim().toLowerCase() === column.trim().toLowerCase()
  );

  return (
    <div className="space-y-3">
      <div className="rounded-control border border-amber-border bg-amber-tint p-3">
        <p className="text-xs font-medium uppercase tracking-wide text-amber">
          Cited cell · Row <span className="font-mono-num">{row}</span> ·{" "}
          {column}
        </p>
        <p className="mt-1 font-mono-num text-sm text-charcoal">{excerpt}</p>
      </div>

      {rows.length > 0 && (
        <div className="overflow-x-auto rounded-control border border-border bg-surface">
          <table className="w-full border-collapse text-left text-xs">
            <thead>
              <tr className="border-b border-border bg-surface-subtle">
                <th className="px-2.5 py-2 font-mono-num font-medium text-muted">
                  #
                </th>
                {headerRow.map((header, idx) => (
                  <th
                    key={`${header}-${idx}`}
                    className={cn(
                      "px-2.5 py-2 font-medium text-charcoal",
                      idx === targetColIndex && "text-amber"
                    )}
                  >
                    {header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.slice(1).map((cells, dataIdx) => {
                const oneBasedRow = dataIdx + 2; // Row 1 is header
                const isTargetRow = oneBasedRow === row;
                return (
                  <tr
                    key={oneBasedRow}
                    className={cn(
                      "border-b border-border last:border-b-0",
                      isTargetRow && "bg-ivory"
                    )}
                  >
                    <td className="px-2.5 py-2 font-mono-num text-muted">
                      {oneBasedRow}
                    </td>
                    {headerRow.map((_, colIdx) => {
                      const isTargetCell =
                        isTargetRow && colIdx === targetColIndex;
                      return (
                        <td
                          key={colIdx}
                          className={cn(
                            "px-2.5 py-2 font-mono-num text-charcoal",
                            isTargetCell &&
                              "bg-amber-tint font-semibold text-amber ring-1 ring-inset ring-amber-border"
                          )}
                        >
                          {cells[colIdx] ?? "—"}
                        </td>
                      );
                    })}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
