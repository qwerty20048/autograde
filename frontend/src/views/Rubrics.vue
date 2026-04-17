<template>
  <div>
    <div class="flex justify-between items-center mb-8">
      <div>
        <h1 class="text-3xl font-black">Rubrics</h1>
        <p class="text-slate-400 text-sm mt-1">Manage your assignment rubrics and model answers</p>
      </div>
      <router-link to="/rubrics/new"
        class="bg-emerald-500 hover:bg-emerald-400 transition font-bold px-5 py-2.5 rounded-xl text-sm">
        + New Rubric
      </router-link>
    </div>

    <div v-if="loading" class="text-center text-slate-500 py-16">Loading…</div>

    <div v-else-if="!rubrics.length" class="text-center py-16">
      <div class="text-4xl mb-4"></div>
      <p class="text-slate-400">No rubrics yet.</p>
      <router-link to="/rubrics/new" class="text-emerald-400 hover:underline text-sm">Create your first →</router-link>
    </div>

    <div v-else class="grid md:grid-cols-2 gap-4">
      <div v-for="r in rubrics" :key="r.id"
           class="bg-slate-800 rounded-xl border border-slate-700 p-6 hover:border-emerald-500/50 transition">
        <div class="flex justify-between items-start mb-3">
          <div>
            <h3 class="font-bold text-lg">{{ r.title }}</h3>
            <p class="text-slate-400 text-sm mt-0.5">{{ r.description || "No description" }}</p>
          </div>
          <button @click="remove(r.id)" class="text-slate-600 hover:text-red-400 transition text-xs"></button>
        </div>
        <p class="text-xs text-slate-500 mb-4">Created {{ formatDate(r.created_at) }}</p>
        <div class="flex gap-2">
          <router-link :to="`/grade?rubric=${r.id}`"
            class="bg-emerald-500/20 text-emerald-400 hover:bg-emerald-500/30 transition
                   text-xs font-semibold px-3 py-1.5 rounded-lg">
            Grade →
          </router-link>
          <router-link :to="`/rubrics/${r.id}`"
            class="bg-slate-700 hover:bg-slate-600 transition text-xs font-semibold px-3 py-1.5 rounded-lg">
            Edit
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getRubrics, deleteRubric } from "../services/api";

const rubrics = ref([]);
const loading = ref(true);

const load = async () => {
  const { data } = await getRubrics();
  rubrics.value  = data;
  loading.value  = false;
};

const remove = async (id) => {
  if (!confirm("Delete this rubric?")) return;
  await deleteRubric(id);
  rubrics.value = rubrics.value.filter(r => r.id !== id);
};

const formatDate = (d) => new Date(d).toLocaleDateString();

onMounted(load);
</script>
