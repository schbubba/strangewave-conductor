import { RemoteKeys } from "../../types/RemoteKeys";
import './ColorButtons.css'

interface ColorButtonsProps {
    onClick: (key: RemoteKeys) => void;
    className?: string;
}

const ColorButtons: React.FC<ColorButtonsProps> = ({
    onClick,
    className
}) => {

    return (
        <div className={className}>
                <div className="container-color-buttons">
                <button className="button-color red" onClick={() => {onClick(RemoteKeys.red)}}>A</button>
                <button className="button-color green" onClick={() => {onClick(RemoteKeys.green)}}>B</button>
                <button className="button-color yellow" onClick={() => {onClick(RemoteKeys.yellow)}}>C</button>
                <button className="button-color cyan" onClick={() => {onClick(RemoteKeys.blue)}}>D</button>
            </div>
        </div>
    );
}

export default ColorButtons;