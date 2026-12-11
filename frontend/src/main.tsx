import { createRoot } from 'react-dom/client';
import { FluentProvider, webLightTheme } from '@fluentui/react-components';
import App from './App';
import './style.css';

createRoot(document.getElementById('root')!).render(<FluentProvider theme={{ ...webLightTheme, colorBrandBackground: '#126256', colorBrandBackgroundHover: '#0c5046', colorBrandBackgroundPressed: '#093d35', colorCompoundBrandStroke: '#126256' }}><App/></FluentProvider>);
