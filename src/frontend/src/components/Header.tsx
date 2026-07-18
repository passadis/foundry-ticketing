import { LifeBuoy, RotateCcw } from "lucide-react";

// To add a real logo: drop the image in src/assets/ and pass its imported
// path as `logoSrc` below (e.g. <Header logoSrc={logo} />). Until then this
// renders a placeholder mark so the layout already reserves the right space.
interface HeaderProps {
  logoSrc?: string;
  showReset: boolean;
  onReset: () => void;
}

export function Header({ logoSrc, showReset, onReset }: HeaderProps) {
  return (
    <header className="flex items-center gap-3 border-b border-slate-200 bg-white px-6 py-4">
      {logoSrc ? (
        <img src={logoSrc} alt="Contoso" className="h-10 w-10 rounded-lg object-contain" />
      ) : (
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-brand-600 text-white">
          <LifeBuoy className="h-6 w-6" strokeWidth={2} />
        </div>
      )}
      <div className="flex-1">
        <h1 className="text-lg font-semibold leading-tight text-slate-900">Contoso HelpDesk Copilot</h1>
        <p className="text-sm leading-tight text-slate-500">IT support assistant</p>
      </div>
      {showReset && (
        <button
          onClick={onReset}
          className="flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-sm text-slate-600 transition hover:border-slate-300 hover:bg-slate-50"
        >
          <RotateCcw className="h-3.5 w-3.5" />
          New chat
        </button>
      )}
    </header>
  );
}
