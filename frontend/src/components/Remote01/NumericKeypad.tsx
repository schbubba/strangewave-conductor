import { RemoteKeys } from "../../types/RemoteKeys";
import FlatButton from "./base/FlatButton";
import './NumericKeypad.css'

interface NumericKeypadProps {
    onClick: (key: RemoteKeys) => void;
    className?: string;
}

const NumericKeypad: React.FC<NumericKeypadProps> = ({
    onClick,
    className
}) => {
    
    return (
        <div className={className}>
            <div className="container-numeric-keypad">
                <div className="row-one">
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key1)}}>1</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key2)}}>2</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key3)}}>3</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key4)}}>4</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key5)}}>5</FlatButton>
                </div>
                <div className="row-two">
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key6)}}>6</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key7)}}>7</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key8)}}>8</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key9)}}>9</FlatButton>
                    <FlatButton className="number-button" onClick={() => {onClick(RemoteKeys.key0)}}>0</FlatButton>
                </div>
            </div>
        </div>
    );
}

export default NumericKeypad;
