import { createRouter, createWebHistory } from "vue-router";
import Dashboard  from "../views/Dashboard.vue";
import Rubrics    from "../views/Rubrics.vue";
import RubricForm from "../views/RubricForm.vue";
import Grade      from "../views/Grade.vue";
import GradeBook  from "../views/GradeBook.vue";
import Result     from "../views/Result.vue";

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/",               component: Dashboard  },
    { path: "/rubrics",        component: Rubrics    },
    { path: "/rubrics/new",    component: RubricForm },
    { path: "/rubrics/:id",    component: RubricForm },
    { path: "/grade",          component: Grade      },
    { path: "/gradebook",      component: GradeBook  },
    { path: "/result/:id",     component: Result     },
  ],
});
