import { Outlet } from 'react-router-dom';
import Sidebar from './Sidebar';
import MobileNav from './MobileNav';
import MobileHeader from './MobileHeader';

export default function Layout() {
  return (
    <div className="min-h-screen">
      <Sidebar />
      <MobileHeader />
      <MobileNav />
      <main className="md:ml-64 min-h-screen p-4 md:p-8 pt-16 pb-24 md:pt-8 md:pb-8">
        <Outlet />
      </main>
    </div>
  );
}
