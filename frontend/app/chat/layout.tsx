export default function ChatLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <div className="h-screen bg-gray-950 text-white">{children}</div>;
}