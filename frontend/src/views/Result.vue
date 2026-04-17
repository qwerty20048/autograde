<template>
  <div class="max-w-3xl">
    <div class="flex items-center gap-3 mb-8">
      <router-link to="/gradebook" class="text-slate-400 hover:text-white text-sm">← Grade Book</router-link>
    </div>

    <div v-if="loading" class="text-center py-16 text-slate-500">Loading result…</div>

    <template v-else-if="sub">
      <!-- Summary card -->
      <div class="bg-slate-800 rounded-2xl border border-slate-700 p-8 mb-6 text-center">
        <div class="text-5xl font-black mb-1" :class="gradeColor(sub.letter_grade)">
          {{ sub.letter_grade }}
        </div>
        <div class="text-xl text-slate-300 mb-1">{{ sub.student_name }}</div>
        <div class="text-4xl font-black text-white mt-3">
          {{ sub.total_score }} <span class="text-slate-400 text-2xl font-normal">/ {{ sub.max_score }}</span>
        </div>
        <div class="text-slate-400 mt-1">{{ sub.percentage }}%</div>

        <!-- Progress bar -->
        <div class="mt-6 bg-slate-700 rounded-full h-3 overflow-hidden">
          <div
            class="h-3 rounded-full transition-all"
            :class="barColor(sub.percentage)"
            :style="{ width: sub.percentage + '%' }"
          />
        </div>
        <div class="text-xs text-slate-500 mt-2">Graded {{ formatDate(sub.graded_at) }}</div>
      </div>

      <!-- Per-question results -->
      <div v-for="(r, i) in sub.results" :key="i"
           class="bg-slate-800 rounded-xl border border-slate-700 p-6 mb-4">
        <div class="flex justify-between items-start mb-3">
          <div>
            <span class="text-xs font-bold text-emerald-400 uppercase tracking-wide">Q{{ i + 1 }}</span>
            <p class="font-semibold mt-1">{{ r.question }}</p>
          </div>
          <div class="text-right shrink-0 ml-4">
            <div class="text-xl font-black" :class="gradeColor(r.letter_grade)">{{ r.letter_grade }}</div>
            <div class="text-sm text-slate-400">{{ r.score }}/{{ r.max_points }}</div>
          </div>
        </div>

        <!-- Student answer -->
        <div class="bg-slate-700/50 rounded-lg p-3 mb-4 text-sm text-slate-300">
          {{ sub.answers[i] || "No answer provided." }}
        </div>

        <!-- Score breakdown -->
        <div class="grid grid-cols-3 gap-3 mb-4">
          <div v-for="(val, key) in r.breakdown" :key="key"
               class="bg-slate-700 rounded-lg p-3 text-center">
            <div class="text-base font-bold text-white">{{ val }}</div>
            <div class="text-xs text-slate-400 mt-0.5">{{ formatKey(key) }}</div>
          </div>
        </div>

        <!-- Similarity bar -->
        <div class="mb-3">
          <div class="flex justify-between text-xs text-slate-400 mb-1">
            <span>Semantic Similarity</span>
            <span>{{ (r.similarity * 100).toFixed(0) }}%</span>
          </div>
          <div class="bg-slate-700 rounded-full h-2">
            <div class="h-2 rounded-full bg-blue-500"
                 :style="{ width: (r.similarity * 100) + '%' }" />
          </div>
        </div>

        <!-- Keyword coverage -->
        <div class="mb-4">
          <div class="flex justify-between text-xs text-slate-400 mb-1">
            <span>Keyword Coverage</span>
            <span>{{ (r.keyword_coverage.coverage * 100).toFixed(0) }}%</span>
          </div>
          <div class="bg-slate-700 rounded-full h-2">
            <div class="h-2 rounded-full bg-amber-500"
                 :style="{ width: (r.keyword_coverage.coverage * 100) + '%' }" />
          </div>
          <div class="flex gap-2 flex-wrap mt-2">
            <span v-for="kw in r.keyword_coverage.hits" :key="kw"
                  class="text-xs bg-emerald-500/20 text-emerald-400 px-2 py-0.5 rounded-full">
               {{ kw }}
            </span>
            <span v-for="kw in r.keyword_coverage.misses" :key="kw"
                  class="text-xs bg-red-500/20 text-red-400 px-2 py-0.5 rounded-full">
               {{ kw }}
            </span>
          </div>
        </div>

        <!-- Feedback -->
        <div class="space-y-1.5">
          <p v-for="fb in r.feedback" :key="fb" class="text-sm text-slate-300">{{ fb }}</p>
        </div>
      </div>

      <!-- Actions -->
      <div class="flex gap-3 mt-6">
        <router-link to="/grade"
          class="bg-emerald-500 hover:bg-emerald-400 transition font-bold px-6 py-3 rounded-xl text-sm">
          Grade Another
        </router-link>
        <router-link to="/gradebook"
          class="border border-slate-600 hover:border-slate-400 transition font-medium px-6 py-3 rounded-xl text-sm text-slate-400">
          Grade Book
        </router-link>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import { getSubmission } from "../services/api";

const route   = useRoute();
const sub     = ref(null);
const loading = ref(true);

onMounted(async () => {
  try {
    const { data } = await getSubmission(route.params.id);
    sub.value = data;
  } finally {
    loading.value = false;
  }
});

const gradeColor = (g) => ({
  A: "text-emerald-400", B: "text-blue-400",
  C: "text-amber-400",   D: "text-orange-400", F: "text-red-400",
}[g] || "text-slate-400");

const barColor = (pct) =>
  pct >= 80 ? "bg-emerald-500" : pct >= 60 ? "bg-amber-500" : "bg-red-500";

const formatDate = (d) => d ? new Date(d).toLocaleString() : "—";

const formatKey = (k) => ({
  similarity_score: "Similarity",
  keyword_score:    "Keywords",
  length_score:     "Length",
}[k] || k);
</script>
