
import './RoundProgress.css'

interface RoundProgressProps {
    progressPercentage: string;
    label?: string;
    hideLabel?: boolean;
}

const RoundProgress: React.FC<RoundProgressProps> = ({
    progressPercentage,
    label,
    hideLabel = false
}) => {
  const pct = Math.min(100, Math.max(0, Number(progressPercentage)));

  return (
    <div
      className="round-progress"
      style={{ ['--rp-progress' as any]: `${pct}%` }}
    >
      <div className="round-progress__inner">
        {!hideLabel && (
          <span className="round-progress__label">
            {label ?? `${pct}%`}
          </span>
        )}
      </div>
    </div>
  );
};

export default RoundProgress