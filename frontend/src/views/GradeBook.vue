<template>
  <div>
    <div class="flex justify-between items-center mb-8">
      <div>
        <h1 class="text-3xl font-black">Grade Book</h1>
        <p class="text-slate-400 text-sm mt-1">All graded submissions</p>
      </div>
      <div class="flex gap-3">
        <select v-model="rubricFilter" @change="load"
                class="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-300 focus:outline-none focus:ring-2 focus:ring-emerald-500">
          <option value="">All Rubrics</option>
          <option v-for="r in rubrics" :key="r.id" :value="r.id">{{ r.title }}</option>
        </select>
        <a :href="exportUrl" target="_blank"
           class="border border-slate-600 hover:border-slate-400 transition text-sm font-medium px-4 py-2 rounded-lg text-slate-400 flex items-center gap-1.5">
           Export CSV
        </a>
      </div>
    </div>

    <!-- Stats row -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
      <div class="bg-slate-800 rounded-xl border border-slate-700 p-5">
        <div class="text-xs text-slate-400 mb-1">Total Graded</div>
        <div class="text-2xl font-black text-emerald-400">{{ submissions.length }}</div>
      </div>
      <div class="bg-slate-800 rounded-xl border border-slate-700 p-5">
        <div class="text-xs text-slate-400 mb-1">Class Average</div>
        <div class="text-2xl font-black text-blue-400">{{ avg }}%</div>
      </div>
      <div class="bg-slate-800 rounded-xl border border-slate-700 p-5">
        <div class="text-xs text-slate-400 mb-1">Passing Rate</div>
        <div class="text-2xl font-black text-emerald-400">{{ passRate }}%</div>
      </div>
      <div class="bg-slate-800 rounded-xl border border-slate-700 p-5">
        <div class="text-xs text-slate-400 mb-1">Top Score</div>
        <div class="text-2xl font-black text-amber-400">{{ topScore }}%</div>
      </div>
    </div>

    <!-- Grade distribution bars -->
    <div class="bg-slate-800 rounded-xl border border-slate-700 p-6 mb-6">
      <h2 class="font-bold mb-4 text-sm text-slate-400 uppercase tracking-wide">Grade Distribution</h2>
      <div class="flex items-end gap-4 h-24">
        <div v-for="(count, grade) in distribution" :key="grade" class="flex-1 flex flex-col items-center gap-1">
          <span class="text-xs text-slate-400">{{ count }}</span>
          <div class="w-full rounded-t-lg transition-all" :class="gradeBarColor(grade)"
               :style="{ height: barHeight(count) + 'px' }" />
          <span class="text-xs font-bold" :class="gradeTextColor(grade)">{{ grade }}</span>
        </div>
      </div>
    </div>

    <!-- Table -->
    <div class="bg-slate-800 rounded-xl border border-slate-700 overflow-hidden">
      <div v-if="loading" class="p-8 text-center text-slate-500">Loading…</div>
      <div v-else-if="!submissions.length" class="p-8 text-center text-slate-500">
        No submissions yet.
        <router-link to="/grade" class="text-emerald-400 hover:underline ml-1">Grade one →</router-link>
      </div>
      <table v-else class="w-full text-sm">
        <thead class="text-slate-400 text-xs uppercase border-b border-slate-700 bg-slate-800/80">
          <tr>
            <th class="px-6 py-3 text-left cursor-pointer hover:text-white" @click="sort('student_name')">Student</th>
            <th class="px-6 py-3 text-left cursor-pointer hover:text-white" @click="sort('percentage')">Score</th>
            <th class="px-6 py-3 text-left">Grade</th>
            <th class="px-6 py-3 text-left">Date</th>
            <th class="px-6 py-3 text-left"></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in sorted" :key="s.id"
              class="border-b border-slate-700/50 hover:bg-slate-700/30">
            <td class="px-6 py-3 font-medium">{{ s.student_name }}</td>
            <td class="px-6 py-3">
              <div class="flex items-center gap-2">
                <div class="bg-slate-700 rounded-full h-1.5 w-20 overflow-hidden">
                  <div class="h-1.5 rounded-full" :class="barColor(s.percentage)"
                       :style="{ width: s.percentage + '%' }" />
                </div>
                <span>{{ s.percentage }}%</span>
              </div>
            </td>
            <td class="px-6 py-3">
              <span class="px-2 py-0.5 rounded text-xs font-bold"
                    :class="gradeBadge(s.letter_grade)">
                {{ s.letter_grade }}
              </span>
            </td>
            <td class="px-6 py-3 text-slate-400">{{ formatDate(s.graded_at) }}</td>
            <td class="px-6 py-3">
              <router-link :to="`/result/${s.id}`"
                class="text-emerald-400 hover:underline text-xs">View →</router-link>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { getRubrics, getSubmissions, exportCsv } from "../services/api";

const submissions  = ref([]);
const rubrics      = ref([]);
const rubricFilter = ref("");
const loading      = ref(true);
const sortKey      = ref("graded_at");
const sortDir      = ref(-1);

const load = async () => {
  loading.value = true;
  const { data } = await getSubmissions(rubricFilter.value || undefined);
  submissions.value = data;
  loading.value = false;
};

onMounted(async () => {
  const { data } = await getRubrics();
  rubrics.value  = data;
  await load();
});

const sort = (key) => {
  if (sortKey.value === key) sortDir.value *= -1;
  else { sortKey.value = key; sortDir.value = -1; }
};

const sorted = computed(() => [...submissions.value].sort((a, b) => {
  const av = a[sortKey.value], bv = b[sortKey.value];
  return typeof av === "string"
    ? av.localeCompare(bv) * sortDir.value
    : (av - bv) * sortDir.value;
}));

const avg = computed(() => {
  if (!submissions.value.length) return "—";
  return (submissions.value.reduce((s, x) => s + x.percentage, 0) / submissions.value.length).toFixed(1);
});
const passRate = computed(() => {
  if (!submissions.value.length) return "—";
  const p = submissions.value.filter(x => x.percentage >= 60).length;
  return ((p / submissions.value.length) * 100).toFixed(0);
});
const topScore = computed(() =>
  submissions.value.length ? Math.max(...submissions.value.map(x => x.percentage)).toFixed(1) : "—"
);

const distribution = computed(() => {
  const dist = { A: 0, B: 0, C: 0, D: 0, F: 0 };
  submissions.value.forEach(s => { if (s.letter_grade in dist) dist[s.letter_grade]++; });
  return dist;
});

const maxCount  = computed(() => Math.max(...Object.values(distribution.value), 1));
const barHeight = (count) => Math.max((count / maxCount.value) * 80, count > 0 ? 8 : 0);

const exportUrl     = computed(() => exportCsv(rubricFilter.value || undefined));
const formatDate    = (d) => d ? new Date(d).toLocaleDateString() : "—";
const barColor      = (p) => p >= 80 ? "bg-emerald-500" : p >= 60 ? "bg-amber-500" : "bg-red-500";
const gradeBarColor = (g) => ({ A: "bg-emerald-500", B: "bg-blue-500", C: "bg-amber-500", D: "bg-orange-500", F: "bg-red-500" }[g]);
const gradeTextColor= (g) => ({ A: "text-emerald-400", B: "text-blue-400", C: "text-amber-400", D: "text-orange-400", F: "text-red-400" }[g]);
const gradeBadge    = (g) => ({ A: "bg-emerald-500/20 text-emerald-400", B: "bg-blue-500/20 text-blue-400", C: "bg-amber-500/20 text-amber-400", D: "bg-orange-500/20 text-orange-400", F: "bg-red-500/20 text-red-400" }[g]);
</script>
