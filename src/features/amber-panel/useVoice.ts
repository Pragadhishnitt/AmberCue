import { useCallback, useEffect, useRef, useState } from "react";

interface SpeechRecognitionAlternativeLike {
  transcript: string;
}

interface SpeechRecognitionResultLike {
  isFinal: boolean;
  length: number;
  0: SpeechRecognitionAlternativeLike;
}

interface SpeechRecognitionEventLike {
  resultIndex: number;
  results: ArrayLike<SpeechRecognitionResultLike>;
}

interface SpeechRecognitionErrorEventLike {
  error: string;
}

interface SpeechRecognitionLike {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  onresult: ((ev: SpeechRecognitionEventLike) => void) | null;
  onerror: ((ev: SpeechRecognitionErrorEventLike) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort: () => void;
}

type SpeechRecognitionCtor = new () => SpeechRecognitionLike;

interface WindowWithSpeech extends Window {
  SpeechRecognition?: SpeechRecognitionCtor;
  webkitSpeechRecognition?: SpeechRecognitionCtor;
}

function getSpeechRecognitionCtor(): SpeechRecognitionCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as WindowWithSpeech;
  return w.SpeechRecognition ?? w.webkitSpeechRecognition ?? null;
}

function selectPreferredVoice(
  voices: Array<SpeechSynthesisVoice>,
  lang = "en"
): SpeechSynthesisVoice | null {
  if (voices.length === 0) return null;
  const prefix = lang.toLowerCase().split("-")[0] ?? "en";
  const matchingLang = voices.filter((v) =>
    v.lang.toLowerCase().startsWith(prefix)
  );
  const googleVoice = matchingLang.find((v) =>
    v.name.toLowerCase().includes("google")
  );
  if (googleVoice) return googleVoice;
  if (matchingLang[0]) return matchingLang[0];
  return voices[0] ?? null;
}

export function useVoice({
  projectId,
  onTranscript,
}: {
  projectId: string | undefined;
  onTranscript: (text: string) => void;
}) {
  const [listening, setListening] = useState(false);
  const [speakingMessageId, setSpeakingMessageId] = useState<string | null>(
    null
  );
  const [muted, setMuted] = useState(false);
  const [voiceNote, setVoiceNote] = useState<string | null>(null);

  const recognitionRef = useRef<SpeechRecognitionLike | null>(null);

  const stopListening = useCallback(() => {
    try {
      recognitionRef.current?.abort();
    } catch {
      // Ignore abort errors
    }
    recognitionRef.current = null;
    setListening(false);
  }, []);

  const stopSpeaking = useCallback(() => {
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    setSpeakingMessageId(null);
  }, []);

  // Stop speech recognition and playback whenever switching projects or unmounting
  useEffect(() => {
    stopListening();
    stopSpeaking();
    setVoiceNote(null);
    return () => {
      stopListening();
      stopSpeaking();
    };
  }, [projectId, stopListening, stopSpeaking]);

  const startListening = useCallback(() => {
    setVoiceNote(null);
    const Ctor = getSpeechRecognitionCtor();
    if (!Ctor) {
      setVoiceNote(
        "Speech recognition is unavailable in this browser. Type your question below."
      );
      return;
    }

    if (listening) {
      try {
        recognitionRef.current?.stop();
      } catch {
        stopListening();
      }
      return;
    }

    try {
      const rec = new Ctor();
      rec.continuous = false;
      rec.interimResults = false;
      rec.lang = "en-US";

      rec.onresult = (event) => {
        const chunks: Array<string> = [];
        for (let i = event.resultIndex; i < event.results.length; i += 1) {
          const result = event.results[i];
          if (result && result.isFinal && result[0]) {
            chunks.push(result[0].transcript);
          }
        }
        const finalTranscript = chunks.join(" ").trim();
        if (finalTranscript) {
          onTranscript(finalTranscript);
        }
      };

      rec.onerror = (event) => {
        if (
          event.error === "not-allowed" ||
          event.error === "service-not-allowed"
        ) {
          setVoiceNote(
            "Microphone permission denied. Typed questions work identically."
          );
        } else {
          setVoiceNote(
            "Dictation did not complete. You can continue typing below."
          );
        }
        setListening(false);
      };

      rec.onend = () => {
        setListening(false);
        recognitionRef.current = null;
      };

      recognitionRef.current = rec;
      setListening(true);
      rec.start();
    } catch {
      setListening(false);
      setVoiceNote(
        "Microphone could not be started. Continue typing your question below."
      );
    }
  }, [listening, onTranscript, stopListening]);

  const toggleSpeakMessage = useCallback(
    (messageId: string, text: string) => {
      if (speakingMessageId === messageId) {
        stopSpeaking();
        return;
      }

      if (muted) {
        setVoiceNote("Voice playback is muted.");
        return;
      }

      if (typeof window === "undefined" || !("speechSynthesis" in window)) {
        setVoiceNote("Browser voice playback is unavailable.");
        return;
      }

      const synth = window.speechSynthesis;
      synth.cancel();

      const voices = synth.getVoices();
      const preferred = selectPreferredVoice(voices, "en");
      if (voices.length === 0) {
        setVoiceNote("No browser speech voices installed.");
      }

      const utterance = new SpeechSynthesisUtterance(text);
      if (preferred) {
        utterance.voice = preferred;
      }
      utterance.onend = () => {
        setSpeakingMessageId(null);
      };
      utterance.onerror = () => {
        setSpeakingMessageId(null);
      };
      setSpeakingMessageId(messageId);
      synth.speak(utterance);
    },
    [muted, speakingMessageId, stopSpeaking]
  );

  const toggleMute = useCallback(() => {
    setMuted((prev) => {
      const next = !prev;
      if (next) {
        stopSpeaking();
      }
      return next;
    });
  }, [stopSpeaking]);

  return {
    listening,
    speakingMessageId,
    muted,
    voiceNote,
    startListening,
    stopListening,
    toggleSpeakMessage,
    stopSpeaking,
    toggleMute,
  };
}
