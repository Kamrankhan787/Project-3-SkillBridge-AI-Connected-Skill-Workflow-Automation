import './globals.css';

export const metadata = {
  title: 'SkillBridge AI — Connected Skill Workflow Automation',
  description: 'Bridges Google Drive document intelligence with reusable AI skills. Enter a plain-English request to discover, extract, process, and verify results.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>⚡</text></svg>" />
      </head>
      <body>{children}</body>
    </html>
  );
}
