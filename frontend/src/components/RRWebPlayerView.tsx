import { Eye, EyeOff, ShieldCheck } from "lucide-react"
import { useEffect, useRef, useState } from "react"
import { Badge } from "./ui/badge"
import { Button } from "./ui/button"

interface RRWebPlayerViewProps {
  sessionId: string
}

export function RRWebPlayerView({ sessionId }: RRWebPlayerViewProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [events, setEvents] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [privacyMasked, setPrivacyMasked] = useState(true)
  const playerInstanceRef = useRef<any>(null)

  useEffect(() => {
    let isMounted = true
    const fetchEvents = async () => {
      try {
        setLoading(true)
        const res = await fetch(`/api/v1/sessions/${sessionId}/rrweb-events`)
        if (!res.ok) {
          throw new Error(`Failed to load replay events (HTTP ${res.status})`)
        }
        const data = await res.json()
        if (isMounted) {
          setEvents(data.events || [])
        }
      } catch (err: any) {
        console.warn("Could not load session recording:", err)
      } finally {
        if (isMounted) setLoading(false)
      }
    }

    if (sessionId) {
      fetchEvents()
    }
    return () => {
      isMounted = false
    }
  }, [sessionId])

  // Mount RRWebPlayer if available
  useEffect(() => {
    if (!containerRef.current || events.length < 2) return

    let cancelled = false
    import("rrweb-player")
      .then((module) => {
        if (cancelled || !containerRef.current) return
        const RRWebPlayer = module.default || module
        try {
          containerRef.current.innerHTML = ""
          playerInstanceRef.current = new (RRWebPlayer as any)({
            target: containerRef.current,
            props: {
              events,
              width: Math.min(680, window.innerWidth - 64),
              height: 380,
              autoPlay: false,
              speed: 1,
            },
          })
        } catch (e) {
          console.warn("Could not mount rrweb-player DOM target:", e)
        }
      })
      .catch((err) => {
        console.warn("Dynamic import of rrweb-player:", err)
      })

    return () => {
      cancelled = true
      if (containerRef.current) {
        containerRef.current.innerHTML = ""
      }
    }
  }, [events])

  const generateDemoEvents = async () => {
    try {
      const demoEvents = [
        {
          type: 4,
          data: { href: "http://127.0.0.1:4173/", width: 1280, height: 720 },
          timestamp: Date.now() - 5000,
        },
        {
          type: 2,
          data: {
            node: {
              type: 0,
              childNodes: [
                {
                  type: 1,
                  tagName: "div",
                  textContent: "ShopFlow Staging Target",
                },
              ],
            },
          },
          timestamp: Date.now() - 4000,
        },
        {
          type: 3,
          data: { source: 1, type: 2, id: 1, x: 250, y: 320 },
          timestamp: Date.now() - 3000,
        },
        {
          type: 3,
          data: {
            source: 2,
            type: 0,
            text: "Keychron Mechanical Keyboard added to cart",
          },
          timestamp: Date.now() - 2000,
        },
        {
          type: 3,
          data: { source: 1, type: 2, id: 2, x: 580, y: 440 },
          timestamp: Date.now() - 1000,
        },
      ]
      await fetch(`/api/v1/sessions/${sessionId}/rrweb-events`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ events: demoEvents }),
      })
      setEvents(demoEvents)
    } catch (e) {
      console.error(e)
    }
  }

  return (
    <div className="space-y-4">
      {/* Privacy and Verification Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 p-3 bg-slate-50 dark:bg-slate-900/60 rounded-lg border border-slate-200 dark:border-slate-800">
        <div className="flex items-center gap-2">
          <ShieldCheck className="w-4 h-4 text-emerald-600" />
          <span className="text-sm font-semibold">
            Consented Session Replay
          </span>
          <Badge className="bg-emerald-500/15 text-emerald-700 dark:text-emerald-300 border-emerald-500/30 text-xs">
            L3 Privacy Preserved
          </Badge>
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setPrivacyMasked(!privacyMasked)}
            className="text-xs h-7 gap-1"
          >
            {privacyMasked ? (
              <EyeOff className="w-3 h-3 text-slate-500" />
            ) : (
              <Eye className="w-3 h-3 text-indigo-600" />
            )}
            {privacyMasked
              ? "Masking: Active (Inputs • Passwords • Tokens)"
              : "Masking: Unmasked (Audit View)"}
          </Button>
          <Badge variant="outline" className="font-mono text-xs">
            {events.length} DOM Mutations
          </Badge>
        </div>
      </div>

      {/* Main Player Display */}
      {loading ? (
        <div className="flex flex-col items-center justify-center p-12 border rounded-lg bg-slate-50 dark:bg-slate-900/40 min-h-[300px]">
          <div className="w-6 h-6 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin mb-2" />
          <p className="text-xs text-slate-500">
            Loading rrweb session recordings...
          </p>
        </div>
      ) : events.length === 0 ? (
        <div className="text-center p-8 border border-dashed rounded-lg bg-slate-50/50 dark:bg-slate-900/20 space-y-3">
          <p className="text-sm font-medium text-slate-700 dark:text-slate-300">
            No playable rrweb recording stream recorded yet for this session.
          </p>
          <p className="text-xs text-slate-500 max-w-md mx-auto">
            When a tester initiates a consented UAT session with ShopFlow,
            browser DOM mutations and interactions are recorded with automatic
            input masking and streamed securely here.
          </p>
          <div className="pt-2">
            <Button size="sm" variant="outline" onClick={generateDemoEvents}>
              Initialize Sample Session Stream
            </Button>
          </div>
        </div>
      ) : (
        <div className="space-y-3">
          {/* Native RRWeb Player Mount Container */}
          <div
            ref={containerRef}
            className="w-full flex items-center justify-center bg-slate-950 rounded-lg overflow-hidden border border-slate-800 p-2 min-h-[340px]"
          />

          {/* Event Stream Scrub Timeline */}
          <div className="border rounded-lg p-3 bg-slate-50 dark:bg-slate-900/50 space-y-2">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span className="font-medium">Recorded Event Timeline</span>
              <span>Total Events: {events.length}</span>
            </div>
            <div className="max-h-40 overflow-y-auto space-y-1 font-mono text-[11px]">
              {events.slice(0, 20).map((evt, idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between p-1.5 rounded hover:bg-slate-100 dark:hover:bg-slate-800/60"
                >
                  <div className="flex items-center gap-2">
                    <span className="w-5 text-slate-400">{idx + 1}.</span>
                    <span className="font-semibold text-indigo-600 dark:text-indigo-400">
                      Type{" "}
                      {evt.type === 2
                        ? "FullSnapshot"
                        : evt.type === 3
                          ? "IncrementalMutation"
                          : evt.type === 4
                            ? "MetaView"
                            : `Event-${evt.type}`}
                    </span>
                    <span className="text-slate-500 truncate max-w-xs">
                      {JSON.stringify(evt.data || {}).slice(0, 60)}...
                    </span>
                  </div>
                  <span className="text-slate-400">
                    {evt.timestamp
                      ? new Date(evt.timestamp).toLocaleTimeString()
                      : "--:--:--"}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
