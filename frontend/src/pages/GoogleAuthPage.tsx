import React, { useEffect, useState } from 'react';
import { CapacitorHttp } from '@capacitor/core'
import { IonContent, IonPage, IonButton, IonHeader, IonTitle, IonToolbar } from '@ionic/react';
import { OAuth2Client } from '@byteowls/capacitor-oauth2';

const GoogleAuthPage: React.FC = () => {

  useEffect(() => {
    
  }, []);

  const oauth2Options = {
    authorizationBaseUrl: 'https://accounts.google.com/o/oauth2/auth',
    accessTokenEndpoint: 'https://www.googleapis.com/oauth2/v4/token',
    scope: 'openid email profile https://www.googleapis.com/auth/drive.file https://www.googleapis.com/auth/drive.readonly',
    resourceUrl: 'https://www.googleapis.com/userinfo/v2/me',
    logsEnabled: true,
    web: {
      appId: import.meta.env.VITE_GOOGLE_DRIVE_OAUTH_CLIENT_ID_WEB,
      responseType: 'code',
      redirectUrl: 'http://localhost:8100',
      windowOptions: 'height=600,left=0,top=0'
    },
    android: {
      appId: import.meta.env.VITE_GOOGLE_DRIVE_OAUTH_CLIENT_ID_ANDROID,
      responseType: 'code',
      redirectUrl: 'com.stragewave.apps.media:/'
    },
    ios: {
      appId: import.meta.env.VITE_GOOGLE_DRIVE_OAUTH_CLIENT_ID_ISO,
      responseType: 'code',
      redirectUrl: 'com.stragewave.apps.media:/'
    }
  };

  const authenticateWithGoogle = async () => {
    try {
      console.debug(`oauth2Options: ${JSON.stringify(oauth2Options)}`);
      const userResponse = await OAuth2Client.authenticate(oauth2Options);
      const userData = {
        fullName: userResponse.name || userResponse.displayName,
        avatar: userResponse.picture,
        accessToken: userResponse.access_token,
        refreshToken: userResponse.authorization_response?.refresh_token
      };
      console.debug('User Data:', userData);
      const token = userData.accessToken;

      await getGoogleDriveFiles(token);
      // Add your logic here to handle the authenticated user data
    } catch (error) {
      console.error('Authentication Error:', error);
    }
  };

  const getGoogleDriveDrives = async (accessToken: string) => {
    const token = accessToken;
  
    const options = {
      url: 'https://www.googleapis.com/drive/v3/drives',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/json'
      }
    };
  
    try {
      const response = await CapacitorHttp.get(options);
      console.debug('Google Drive Drives:', response.data);
    } catch (error) {
      console.error('Error fetching Google Drive drives:', error);
    }
  };


  
  const getGoogleDriveFiles = async (accessToken: string) => {
    const token = accessToken;
  
    const options = {
      url: 'https://www.googleapis.com/drive/v3/files',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'application/json'
      }
    };
  
    try {
      const response = await CapacitorHttp.get(options);
      console.debug('Google Drive Files:', response.data);
    } catch (error) {
      console.error('Error fetching Google Drive files:', error);
    }
  };

  const logout = async () => {
    try {
      await OAuth2Client.logout({});
      console.debug('Logged out successfully');
      // Add your logout logic here
    } catch (error) {
      console.error('Logout Error:', error);
    }
  };

  return (
    <IonPage>
        <IonHeader>
            <IonToolbar>
                <IonTitle>Test</IonTitle>
            </IonToolbar>
        </IonHeader>
      <IonContent>
        <IonButton 
          expand="block" 
          className="submit-button"
          onClick={authenticateWithGoogle}
        >
          Authenticate with Google
        </IonButton>
        <IonButton 
          expand="block" 
          onClick={logout}
        >
          Logout
        </IonButton>
      </IonContent>
    </IonPage>
  );
};

export default GoogleAuthPage;