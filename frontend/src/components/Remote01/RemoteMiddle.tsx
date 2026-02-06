import { IonIcon } from "@ionic/react";
import { caretUp, caretForward, caretDown, caretBack, arrowUndo, home, play, pause } from "ionicons/icons";
import './RemoteMiddle.css'
import FlatButton from "./base/FlatButton";
import { RemoteKeys } from "../../types/RemoteKeys";

interface RemoteMiddleProps {
    onClick: (key: RemoteKeys) => void;
    onTouchStart: (key: RemoteKeys) => void;
    onTouchEnd: (key: RemoteKeys) => void;
    className?: string;
}

export const RemoteMiddle: React.FC<RemoteMiddleProps> = ({
    onClick,
    onTouchStart,
    onTouchEnd,
    className
}) => {
    
    return (
        <div className={className}>
            <div className="container-remote-middle">
                <div className="navigation-pad-border">
                    <div className="navigation-pad">
                        <button className="nav-button top" onClick={() => {onClick(RemoteKeys.up)}} aria-label="Up">
                            <IonIcon icon={caretUp} style={{ color:'rgb(68,68,68)'}} />
                        </button>
                        <button className="nav-button right" 
                            onClick={() => {onClick(RemoteKeys.right)}}>
                            <IonIcon icon={caretForward} style={{ color:'rgb(68,68,68)'}}/>
                        </button>
                        <button className="nav-button bottom" onClick={() => {onClick(RemoteKeys.down)}} aria-label="Down">
                            <IonIcon icon={caretDown} style={{ color:'rgb(68,68,68)'}}/>
                        </button>
                        <button className="nav-button left" 
                            onClick={() => {onClick(RemoteKeys.left)}}
                            aria-label="Left">
                            <IonIcon icon={caretBack} style={{ color:'rgb(68,68,68)'}}/>
                        </button>
                        <button className="nav-button center" onClick={() => {onClick(RemoteKeys.select)}} aria-label="OK">OK</button>
                    </div>
                </div>
                <div className="container-buttons-control">
                    <FlatButton onClick={() => {onClick(RemoteKeys.back)}}>
                        <IonIcon icon={arrowUndo} />
                    </FlatButton>
                    <FlatButton onClick={() => {onClick(RemoteKeys.home)}}>
                        <IonIcon icon={home} color='primary' />
                    </FlatButton>
                    <FlatButton className="button-play-pause" onClick={() => {onClick(RemoteKeys.pause_play)}}>
                        <IonIcon className="icon-play" icon={play} />
                        <IonIcon icon={pause} />
                    </FlatButton>
                </div>
            </div>    
        </div>            
    )

}

export default RemoteMiddle;