<template>
  <div class="min-h-screen bg-slate-900 text-slate-100">
    <nav class="border-b border-slate-700 bg-slate-900/80 backdrop-blur sticky top-0 z-50">
      <div class="max-w-6xl mx-auto px-4 h-14 flex items-center gap-6">
        <span class="font-black text-lg text-emerald-400 tracking-tight"> AutoGrade</span>
        <router-link to="/"           class="nav-link">Dashboard</router-link>
        <router-link to="/rubrics"    class="nav-link">Rubrics</router-link>
        <router-link to="/grade"      class="nav-link">Grade</router-link>
        <router-link to="/gradebook"  class="nav-link">Grade Book</router-link>
      </div>
    </nav>
    <main class="max-w-6xl mx-auto px-4 py-8">
      <router-view />
    </main>
  </div>
</template>

<style>
.nav-link {
  @apply text-sm text-slate-400 hover:text-slate-100 transition font-medium;
}
.nav-link.router-link-active {
  @apply text-emerald-400;
}
</style>
