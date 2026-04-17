<template>
  <div>
    <h1 class="text-3xl font-black mb-2">Dashboard</h1>
    <p class="text-slate-400 mb-8">NLP-powered short-answer grading · TF-IDF + BERT</p>

    <!-- KPI row -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
      <div v-for="kpi in kpis" :key="kpi.label" class="bg-slate-800 rounded-xl p-5 border border-slate-700">
        <div class="text-2xl mb-1">{{ kpi.icon }}</div>
        <div class="text-2xl font-black" :class="kpi.color">{{ kpi.value }}</div>
        <div class="text-xs text-slate-400 mt-1">{{ kpi.label }}</div>
      </div>
    </div>

    <!-- Quick actions -->
    <div class="grid md:grid-cols-3 gap-4 mb-8">
      <router-link to="/rubrics/new"
        class="bg-emerald-500 hover:bg-emerald-400 transition rounded-xl p-6 text-center font-bold text-lg">
         Create Rubric
      </router-link>
      <router-link to="/grade"
        class="bg-slate-700 hover:bg-slate-600 transition rounded-xl p-6 text-center font-bold text-lg">
         Grade Submission
      </router-link>
      <router-link to="/gradebook"
        class="bg-slate-700 hover:bg-slate-600 transition rounded-xl p-6 text-center font-bold text-lg">
         View Grade Book
      </router-link>
    </div>

    <!-- Recent submissions -->
    <div class="bg-slate-800 rounded-xl border border-slate-700 overflow-hidden">
      <div class="px-6 py-4 border-b border-slate-700 flex justify-between items-center">
        <h2 class="font-bold">Recent Submissions</h2>
        <router-link to="/gradebook" class="text-xs text-emerald-400 hover:underline">View all →</router-link>
      </div>
      <div v-if="loading" class="p-8 text-center text-slate-500">Loading…</div>
      <div v-else-if="!submissions.length" class="p-8 text-center text-slate-500">
        No submissions yet. <router-link to="/grade" class="text-emerald-400 hover:underline">Grade one →</router-link>
      </div>
      <table v-else class="w-full text-sm">
        <thead class="text-slate-400 text-xs uppercase border-b border-slate-700">
          <tr>
            <th class="px-6 py-3 text-left">Student</th>
            <th class="px-6 py-3 text-left">Score</th>
            <th class="px-6 py-3 text-left">Grade</th>
            <th class="px-6 py-3 text-left">Date</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in submissions.slice(0,8)" :key="s.id"
              class="border-b border-slate-700/50 hover:bg-slate-700/30 cursor-pointer"
              @click="$router.push(`/result/${s.id}`)">
            <td class="px-6 py-3 font-medium">{{ s.student_name }}</td>
            <td class="px-6 py-3">{{ s.total_score }}/{{ s.max_score }}</td>
            <td class="px-6 py-3">
              <span :class="gradeColor(s.letter_grade)"
                    class="px-2 py-0.5 rounded text-xs font-bold">
                {{ s.letter_grade }}
              </span>
            </td>
            <td class="px-6 py-3 text-slate-400">{{ formatDate(s.graded_at) }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { getSubmissions } from "../services/api";

const submissions = ref([]);
const loading     = ref(true);

onMounted(async () => {
  try {
    const { data } = await getSubmissions();
    submissions.value = data;
  } finally {
    loading.value = false;
  }
});

const kpis = computed(() => {
  const s    = submissions.value;
  const avg  = s.length ? (s.reduce((a, b) => a + b.percentage, 0) / s.length).toFixed(1) : "—";
  const pass = s.filter(x => x.percentage >= 60).length;
  return [
    { icon: "", label: "Total Submissions", value: s.length,     color: "text-emerald-400" },
    { icon: "", label: "Average Score",     value: avg + "%",    color: "text-blue-400"    },
    { icon: "", label: "Passing (≥60%)",    value: pass,         color: "text-emerald-400" },
    { icon: "", label: "Avg Time",          value: "< 10s",      color: "text-amber-400"   },
  ];
});

const gradeColor = (g) => ({
  A: "bg-emerald-500/20 text-emerald-400",
  B: "bg-blue-500/20 text-blue-400",
  C: "bg-amber-500/20 text-amber-400",
  D: "bg-orange-500/20 text-orange-400",
  F: "bg-red-500/20 text-red-400",
}[g] || "bg-slate-600 text-slate-400");

const formatDate = (d) => d ? new Date(d).toLocaleDateString() : "—";
</script>
