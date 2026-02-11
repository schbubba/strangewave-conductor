import ActivityIndicator from "../ActivityIndicator"

interface SeperatorProps {
    active?: boolean;
    speed?: number;
}

export const Seperator: React.FC<SeperatorProps> = ({ 
    active = true,
    speed = 5
}) => {

    return (
        <div>
          <ActivityIndicator height={5} speed={speed} paused={!active} />
        </div>
    )
}