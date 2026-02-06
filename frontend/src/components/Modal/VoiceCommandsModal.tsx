import React, { useState, useEffect, useCallback } from 'react';
import { IonAccordion, IonAccordionGroup, IonItem, IonLabel, IonList, IonIcon, IonButton, IonInput, IonContent, IonModal, IonHeader, IonToolbar, IonTitle, IonButtons, } from '@ionic/react';
import { trash, add, mic, stop } from 'ionicons/icons';
import { VoiceCommands, VoiceCommand } from '../../domains/VoiceCommand/VoiceCommand';
import RoundButton from '../Remote01/base/RoundButton';

interface VoiceCommandsModalProps {
  isOpen: boolean;
  onClose: () => void;
  voiceCommands: VoiceCommands;
  onStartRecording: (commandName: string) => void;
}

const VoiceCommandsModal: React.FC<VoiceCommandsModalProps> = ({
  isOpen,
  onClose,
  voiceCommands,
  onStartRecording
}) => {
  const [customCommands, setCustomCommands] = useState<VoiceCommand[]>([]);
  const [showNewCommandInput, setShowNewCommandInput] = useState(false);
  const [newCommandName, setNewCommandName] = useState('');

  useEffect(() => {
    setCustomCommands(voiceCommands.getAllCommands().filter(cmd => !cmd.readonly));
  }, [voiceCommands]);

  const handleAddCommand = useCallback(() => {
    setShowNewCommandInput(true);
  }, []);

  const handleOnClose = () => {
    setShowNewCommandInput(false);
    onClose();
  }

  const handleInputChange = (event: CustomEvent) => {
    setNewCommandName(event.detail.value || '');
  };

  const handleStartRecording = useCallback(() => {
    if (newCommandName.trim().length > 0) {
      onStartRecording(newCommandName.trim());
      setNewCommandName('');
      setShowNewCommandInput(false);
    }
  }, [newCommandName, onStartRecording]);

  const handleDeleteCommand = useCallback((command: string) => {
    voiceCommands.removeCommand(command);
    setCustomCommands(voiceCommands.getAllCommands().filter(cmd => !cmd.readonly));
  }, [voiceCommands]);

  return (
    <IonModal isOpen={isOpen} onDidDismiss={handleOnClose}>
      <IonHeader>
        <IonToolbar>
          <IonTitle>Voice Commands</IonTitle>
          <IonButtons slot="end">
            <IonButton onClick={handleOnClose}>Close</IonButton>
          </IonButtons>
        </IonToolbar>
      </IonHeader>
      <IonContent>
        {showNewCommandInput ? (
          <div className="ion-padding">
            <h2>New Voice Command</h2>
            <IonInput
                value={newCommandName}
                placeholder="Command name"
                onIonInput={handleInputChange}  // Changed from onIonChange to onIonInput
              />
            <IonButton 
                expand="block" 
                onClick={handleStartRecording} 
                disabled={newCommandName.trim().length === 0}
              >
                <IonIcon icon={mic} slot="start" />
                Start Recording
              </IonButton>
            <IonButton expand="block" onClick={() => setShowNewCommandInput(false)}>
              Cancel
            </IonButton>
            <ol>
              <li>Enter a phrase for your new voice command.</li>
              <li>Tap the button to start recording.</li>
              <li>Use the remote to record button taps.</li>
              <li>
                <span className="nowrap-item">
                  Tap the <RoundButton>
                    <IonIcon icon={stop} color='danger' />
                  </RoundButton> to save your voice command.
                </span>
              </li>
            </ol>
          </div>
        ) : (
          <IonAccordionGroup value="custom">
            <IonAccordion value="custom">
              <IonItem slot="header">
                <IonLabel>Custom Commands</IonLabel>
              </IonItem>
              <div slot="content">
                <IonList>
                  {customCommands.map((cmd) => (
                    <IonItem key={cmd.command}>
                      <IonLabel>{cmd.command}</IonLabel>
                      <IonButton fill="clear" onClick={() => handleDeleteCommand(cmd.command)}>
                        <IonIcon icon={trash} />
                      </IonButton>
                    </IonItem>
                  ))}
                </IonList>
                <IonButton expand="block" onClick={handleAddCommand}>
                  <IonIcon icon={add} slot="start" />
                  Add New Command
                </IonButton>
              </div>
            </IonAccordion>
            <IonAccordion value="default">
              <IonItem slot="header">
                <IonLabel>Default Commands</IonLabel>
              </IonItem>
              <IonList slot="content">
                {voiceCommands.getAllCommands().filter(cmd => cmd.readonly).map((cmd) => (
                  <IonItem key={cmd.command}>
                    <IonLabel>{cmd.command}</IonLabel>
                  </IonItem>
                ))}
              </IonList>
            </IonAccordion>
          </IonAccordionGroup>
        )}
      </IonContent>
    </IonModal>
  );
};

export default VoiceCommandsModal;