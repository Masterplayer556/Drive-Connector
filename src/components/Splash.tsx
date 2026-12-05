import ThemeLogo from "./ThemeLogo";

export default function Splash({ text }: { text?: string }) {
  return (
    <div className="splash">
      <div className="splash-logo">
        <ThemeLogo />
      </div>
      <h1 className="grad-text">Drive Pool</h1>
      {text ? <p className="muted">{text}</p> : <div className="spinner" />}
    </div>
  );
}
