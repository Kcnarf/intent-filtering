"use client"

import { useState } from "react"
import { InfoIcon } from "lucide-react"
import { fetchIntent } from "@/lib/api"
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip"
import type { FilterParamsBody } from "@/lib/types"

interface IntentInputProps {
  contextFilters: FilterParamsBody
  onPendingChange: (filters: FilterParamsBody) => void
}

export function IntentInput({ contextFilters, onPendingChange }: IntentInputProps) {
  const [text, setText] = useState("")
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState<string | null>(null)

  async function handleSubmit() {
    if (!text.trim() || loading) return
    setLoading(true)
    try {
      const result = await fetchIntent(text.trim(), contextFilters)
      onPendingChange(result.filters)
      setMessage(result.message ?? null)
    } catch {
      setMessage("Failed to process intent. Please try again.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-center gap-1.5">
        <label className="text-sm font-medium">Intent filter</label>
        <Tooltip>
          <TooltipTrigger
            render={
              <button type="button" aria-label="How to use the intent filter" />
            }
          >
            <InfoIcon className="size-3.5 text-muted-foreground" />
          </TooltipTrigger>
          <TooltipContent>
            <p>Describe what you want in plain text:</p>
            <ul className="list-disc space-y-1 pl-4">
              <li>
                Press <strong>Enter</strong> to submit (Shift+Enter for a new
                line).
              </li>
              <li>
                By default, only the filters you mention are{" "}
                <strong>updated</strong> — everything else stays as-is.
              </li>
              <li>
                Say &quot;<strong>reset filters</strong>&quot; to clear
                everything; restate anything you want kept (e.g. &quot;reset
                filters but keep the 90s&quot;).
              </li>
              <li>
                Use wording like &quot;<strong>add Comedy</strong>&quot;,
                &quot;<strong>remove Comedy</strong>&quot;, or &quot;Comedy no
                longer required&quot; to tweak a single genre.
              </li>
              <li>
                Enter only fills a <strong>pending</strong> preview (shown as
                an arrow diff) — click <strong>Apply filters</strong> to make
                it active, or <strong>Discard changes</strong> /{" "}
                <strong>Clear all</strong>.
              </li>
            </ul>
          </TooltipContent>
        </Tooltip>
      </div>
      <textarea
        value={text}
        onChange={(e) => {
          setText(e.target.value)
          if (message) setMessage(null)
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault()
            handleSubmit()
          }
        }}
        placeholder='Describe what you want, e.g. "sci-fi from the 90s with a high score"…'
        className="min-h-20 w-full resize-none rounded-lg border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
      />
      {loading && <p className="text-sm text-muted-foreground">Processing…</p>}
      {message && <p className="text-sm text-muted-foreground">{message}</p>}
    </div>
  )
}
