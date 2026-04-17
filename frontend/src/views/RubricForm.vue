<template>
  <div class="max-w-3xl">
    <div class="flex items-center gap-3 mb-8">
      <router-link to="/rubrics" class="text-slate-400 hover:text-white">← Rubrics</router-link>
      <h1 class="text-2xl font-black">{{ isEdit ? "Edit Rubric" : "New Rubric" }}</h1>
    </div>

    <form @submit.prevent="save" class="space-y-6">
      <!-- Title + description -->
      <div class="bg-slate-800 rounded-xl p-6 border border-slate-700 space-y-4">
        <div>
          <label class="label">Assignment Title</label>
          <input v-model="form.title" class="input" placeholder="e.g. Introduction to Machine Learning — Quiz 1" required />
        </div>
        <div>
          <label class="label">Description (optional)</label>
          <textarea v-model="form.description" class="input" rows="2"
            placeholder="Brief description of the assignment…" />
        </div>
      </div>

      <!-- Questions -->
      <div v-for="(q, i) in form.questions" :key="i"
           class="bg-slate-800 rounded-xl p-6 border border-slate-700 space-y-4">
        <div class="flex justify-between items-center">
          <h3 class="font-bold text-emerald-400">Question {{ i + 1 }}</h3>
          <button type="button" @click="removeQ(i)"
                  class="text-xs text-red-400 hover:text-red-300"
                  v-if="form.questions.length > 1">Remove</button>
        </div>

        <div>
          <label class="label">Question Text</label>
          <textarea v-model="q.question" class="input" rows="2"
            placeholder="What is gradient descent?" required />
        </div>
        <div>
          <label class="label">Model Answer (rubric)</label>
          <textarea v-model="q.model_answer" class="input" rows="4"
            placeholder="Gradient descent is an optimization algorithm…" required />
        </div>
        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="label">Keywords (comma-separated)</label>
            <input v-model="q.keywords_raw" class="input"
              placeholder="gradient, optimization, loss function, learning rate" />
          </div>
          <div>
            <label class="label">Max Points</label>
            <input v-model.number="q.max_points" type="number" min="1" max="100" class="input" />
          </div>
        </div>
      </div>

      <button type="button" @click="addQ"
              class="w-full border-2 border-dashed border-slate-600 hover:border-emerald-500 transition
                     rounded-xl py-4 text-slate-400 hover:text-emerald-400 font-medium text-sm">
        + Add Question
      </button>

      <div class="flex gap-3">
        <button type="submit" :disabled="saving"
                class="bg-emerald-500 hover:bg-emerald-400 disabled:opacity-50 transition
                       font-bold px-8 py-3 rounded-xl">
          {{ saving ? "Saving…" : "Save Rubric" }}
        </button>
        <router-link to="/rubrics"
                     class="border border-slate-600 hover:border-slate-400 transition
                            font-medium px-8 py-3 rounded-xl text-slate-400">
          Cancel
        </router-link>
      </div>
    </form>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getRubric, createRubric } from "../services/api";

const route  = useRoute();
const router = useRouter();
const isEdit = computed(() => !!route.params.id);
const saving = ref(false);

const blankQ = () => ({ question: "", model_answer: "", keywords_raw: "", max_points: 10 });

const form = ref({ title: "", description: "", questions: [blankQ()] });

onMounted(async () => {
  if (isEdit.value) {
    const { data } = await getRubric(route.params.id);
    form.value.title       = data.title;
    form.value.description = data.description;
    form.value.questions   = data.questions.map(q => ({
      ...q, keywords_raw: (q.keywords || []).join(", ")
    }));
  }
});

const addQ    = () => form.value.questions.push(blankQ());
const removeQ = (i) => form.value.questions.splice(i, 1);

const save = async () => {
  saving.value = true;
  try {
    const payload = {
      title:       form.value.title,
      description: form.value.description,
      questions:   form.value.questions.map(q => ({
        question:     q.question,
        model_answer: q.model_answer,
        keywords:     q.keywords_raw.split(",").map(k => k.trim()).filter(Boolean),
        max_points:   q.max_points,
      })),
    };
    await createRubric(payload);
    router.push("/rubrics");
  } finally {
    saving.value = false;
  }
};
</script>

<style scoped>
.label { @apply block text-xs font-semibold text-slate-400 uppercase tracking-wide mb-1.5; }
.input { @apply w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2.5 text-sm
                text-slate-100 placeholder-slate-500 focus:outline-none focus:ring-2
                focus:ring-emerald-500 resize-none; }
</style>
