<template>
  <div class="max-w-3xl">
    <h1 class="text-3xl font-black mb-2">Grade Submission</h1>
    <p class="text-slate-400 mb-8">Select a rubric, enter the student's answers, and AutoGrade will score each response.</p>

    <!-- Rubric picker -->
    <div class="bg-slate-800 rounded-xl p-6 border border-slate-700 mb-6">
      <label class="label">Select Rubric</label>
      <select v-model="selectedRubric" @change="loadRubric" class="input">
        <option value="">— choose a rubric —</option>
        <option v-for="r in rubrics" :key="r.id" :value="r.id">{{ r.title }}</option>
      </select>
    </div>

    <div v-if="loadingRubric" class="text-center text-slate-500 py-8">Loading rubric…</div>

    <form v-else-if="rubric" @submit.prevent="submit">
      <!-- Student name -->
      <div class="bg-slate-800 rounded-xl p-6 border border-slate-700 mb-4">
        <label class="label">Student Name</label>
        <input v-model="studentName" class="input" placeholder="e.g. Alex Johnson" required />
      </div>

      <!-- Answers -->
      <div v-for="(q, i) in rubric.questions" :key="i"
           class="bg-slate-800 rounded-xl p-6 border border-slate-700 mb-4 space-y-3">
        <div class="flex justify-between items-start">
          <h3 class="font-semibold text-sm text-emerald-400">Q{{ i + 1 }} · {{ q.max_points }} pts</h3>
        </div>
        <p class="text-slate-200">{{ q.question }}</p>
        <textarea
          v-model="answers[i]"
          class="input"
          rows="4"
          :placeholder="`Student's answer for question ${i + 1}…`"
          required
        />
      </div>

      <button type="submit" :disabled="grading"
              class="w-full bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50
                     transition font-bold py-4 rounded-xl text-lg mt-2">
        {{ grading ? "Grading… (NLP running)" : " Grade Submission" }}
      </button>
    </form>

    <div v-else-if="selectedRubric === ''" class="text-center py-16 text-slate-500">
      Select a rubric above to begin.
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getRubrics, getRubric, gradeSubmission } from "../services/api";

const route  = useRoute();
const router = useRouter();

const rubrics        = ref([]);
const selectedRubric = ref(route.query.rubric || "");
const rubric         = ref(null);
const studentName    = ref("");
const answers        = ref([]);
const grading        = ref(false);
const loadingRubric  = ref(false);

onMounted(async () => {
  const { data } = await getRubrics();
  rubrics.value  = data;
  if (selectedRubric.value) loadRubric();
});

const loadRubric = async () => {
  if (!selectedRubric.value) { rubric.value = null; return; }
  loadingRubric.value = true;
  const { data }      = await getRubric(selectedRubric.value);
  rubric.value        = data;
  answers.value       = Array(data.questions.length).fill("");
  loadingRubric.value = false;
};

const submit = async () => {
  grading.value = true;
  try {
    const { data } = await gradeSubmission({
      rubric_id:    parseInt(selectedRubric.value),
      student_name: studentName.value,
      answers:      answers.value,
    });
    router.push(`/result/${data.submission_id}`);
  } finally {
    grading.value = false;
  }
};
</script>

<style scoped>
.label { @apply block text-xs font-semibold text-slate-400 uppercase tracking-wide mb-1.5; }
.input { @apply w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2.5 text-sm
                text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2
                focus:ring-emerald-500 resize-none; }
</style>
