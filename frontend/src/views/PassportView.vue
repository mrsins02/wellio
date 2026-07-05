<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue';
import { useQuery, useMutation, useQueryClient } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { Save, Pencil } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import Select from '@/components/ui/Select.vue';
import Badge from '@/components/ui/Badge.vue';
import Progress from '@/components/ui/Progress.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import ErrorState from '@/components/common/ErrorState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import { passportApi } from '@/api/passport';
import { useToast } from '@/composables/useToast';
import { apiErrorMessage } from '@/composables/useApiError';
import type { HealthPassportUpdate } from '@/types/api';

const { t } = useI18n();
const qc = useQueryClient();
const toast = useToast();

const { data, isLoading, isError, refetch } = useQuery({
  queryKey: ['passport'],
  queryFn: () => passportApi.get(),
});

const editing = ref(false);
const form = reactive<HealthPassportUpdate>({});

watch(
  data,
  (p) => {
    if (p) {
      Object.assign(form, {
        age: p.age,
        biological_sex: p.biological_sex,
        height_cm: p.height_cm,
        weight_kg: p.weight_kg,
        occupation: p.occupation,
        activity_level: p.activity_level,
        sleep_hours: p.sleep_hours,
        smoking: p.smoking,
        alcohol: p.alcohol,
        stress_level: p.stress_level,
        diet: p.diet,
      });
    }
  },
  { immediate: true },
);

const completion = computed(() => {
  const p = data.value;
  if (!p) return 0;
  const fields = [
    p.age,
    p.biological_sex !== 'unknown' ? p.biological_sex : null,
    p.height_cm,
    p.weight_kg,
    p.occupation,
    p.activity_level !== 'unknown' ? p.activity_level : null,
    p.sleep_hours,
    p.smoking !== 'unknown' ? p.smoking : null,
    p.alcohol !== 'unknown' ? p.alcohol : null,
    p.diet,
  ];
  const filled = fields.filter((f) => f !== null && f !== undefined && f !== '').length;
  return Math.round((filled / fields.length) * 100);
});

const sexOptions = ['male', 'female', 'intersex', 'unknown'].map((v) => ({ value: v, label: v }));
const activityOptions = ['sedentary', 'light', 'moderate', 'active', 'very_active', 'unknown'].map(
  (v) => ({ value: v, label: v.replace('_', ' ') }),
);
const smokingOptions = ['never', 'former', 'current', 'unknown'].map((v) => ({ value: v, label: v }));
const alcoholOptions = ['none', 'occasional', 'regular', 'unknown'].map((v) => ({ value: v, label: v }));

const updateMutation = useMutation({
  mutationFn: (payload: HealthPassportUpdate) => passportApi.update(payload),
  onSuccess: () => {
    qc.invalidateQueries({ queryKey: ['passport'] });
    editing.value = false;
    toast.success(t('passport.updated'));
  },
  onError: (err) => toast.error(t('common.somethingWrong'), apiErrorMessage(err)),
});

function toNum(v: unknown): number | null {
  if (v === '' || v === null || v === undefined) return null;
  const n = Number(v);
  return Number.isNaN(n) ? null : n;
}

function save() {
  updateMutation.mutate({
    age: toNum(form.age),
    biological_sex: form.biological_sex,
    height_cm: toNum(form.height_cm),
    weight_kg: toNum(form.weight_kg),
    occupation: form.occupation || null,
    activity_level: form.activity_level,
    sleep_hours: toNum(form.sleep_hours),
    smoking: form.smoking,
    alcohol: form.alcohol,
    stress_level: toNum(form.stress_level),
    diet: form.diet || null,
  });
}
</script>

<template>
  <div>
    <PageHeader :title="t('passport.title')" :subtitle="t('app.tagline')">
      <template #actions>
        <Button v-if="!editing" variant="secondary" @click="editing = true">
          <Pencil class="h-4 w-4" />{{ t('common.edit') }}
        </Button>
        <template v-else>
          <Button variant="ghost" @click="editing = false">{{ t('common.cancel') }}</Button>
          <Button :loading="updateMutation.isPending.value" @click="save">
            <Save class="h-4 w-4" />{{ t('common.save') }}
          </Button>
        </template>
      </template>
    </PageHeader>

    <div v-if="isLoading" class="space-y-4">
      <Skeleton height="80px" />
      <Skeleton height="200px" />
    </div>
    <ErrorState v-else-if="isError" @retry="refetch()" />

    <template v-else-if="data">
      <!-- Completion -->
      <Card class="mb-5">
        <div class="mb-2 flex items-center justify-between">
          <span class="text-sm font-medium text-text-secondary">{{ t('passport.completion') }}</span>
          <span class="text-sm font-semibold text-primary">{{ completion }}%</span>
        </div>
        <Progress :value="completion" variant="accent" />
        <p v-if="data.ai_summary" class="mt-4 rounded-md bg-surface/50 p-3 text-sm text-text-secondary">
          <span class="font-semibold text-secondary">{{ t('passport.aiSummary') }}: </span>
          {{ data.ai_summary }}
        </p>
      </Card>

      <div class="grid gap-5 lg:grid-cols-2">
        <!-- Personal + Lifestyle -->
        <Card>
          <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('passport.personal') }}</h2>
          <div class="grid grid-cols-2 gap-4">
            <Input v-model="form.age" type="number" :label="t('passport.age')" :disabled="!editing" />
            <Select
              v-model="form.biological_sex as string"
              :label="t('passport.sex')"
              :options="sexOptions"
              :disabled="!editing"
            />
            <Input v-model="form.height_cm" type="number" :label="t('passport.height')" :disabled="!editing" />
            <Input v-model="form.weight_kg" type="number" :label="t('passport.weight')" :disabled="!editing" />
            <Input :model-value="data.bmi?.toFixed(1) ?? '—'" :label="t('passport.bmi')" disabled />
            <Input v-model="form.occupation" :label="t('passport.occupation')" :disabled="!editing" />
          </div>
        </Card>

        <Card>
          <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('passport.lifestyle') }}</h2>
          <div class="grid grid-cols-2 gap-4">
            <Select
              v-model="form.activity_level as string"
              :label="t('passport.activity')"
              :options="activityOptions"
              :disabled="!editing"
            />
            <Input v-model="form.sleep_hours" type="number" :label="t('passport.sleep')" :disabled="!editing" />
            <Select
              v-model="form.smoking as string"
              :label="t('passport.smoking')"
              :options="smokingOptions"
              :disabled="!editing"
            />
            <Select
              v-model="form.alcohol as string"
              :label="t('passport.alcohol')"
              :options="alcoholOptions"
              :disabled="!editing"
            />
            <Input v-model="form.stress_level" type="number" :label="t('passport.stress')" :disabled="!editing" />
            <Input v-model="form.diet" :label="t('passport.diet')" :disabled="!editing" />
          </div>
        </Card>

        <!-- Allergies -->
        <Card>
          <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('passport.allergies') }}</h2>
          <div v-if="data.allergies.length" class="flex flex-wrap gap-2">
            <Badge v-for="a in data.allergies" :key="a.id" variant="warning">
              {{ a.allergen }}<span v-if="a.severity"> · {{ a.severity }}</span>
            </Badge>
          </div>
          <p v-else class="text-sm text-text-muted">{{ t('passport.noAllergies') }}</p>
        </Card>

        <!-- Medical history -->
        <Card>
          <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('passport.medicalHistory') }}</h2>
          <div v-if="data.conditions.length" class="space-y-2">
            <div
              v-for="c in data.conditions"
              :key="c.id"
              class="flex items-center justify-between rounded-md border border-divider p-2.5 text-sm"
            >
              <span class="text-text-primary">{{ c.disease_name }}</span>
              <Badge v-if="c.status" variant="info">{{ c.status }}</Badge>
            </div>
          </div>
          <p v-else class="text-sm text-text-muted">{{ t('passport.noConditions') }}</p>
        </Card>

        <!-- Medications -->
        <Card>
          <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('passport.medications') }}</h2>
          <div v-if="data.medications.length" class="space-y-2">
            <div
              v-for="m in data.medications"
              :key="m.id"
              class="flex items-center justify-between rounded-md border border-divider p-2.5 text-sm"
            >
              <span class="text-text-primary">
                {{ m.medication_name }}
                <span v-if="m.dose" class="text-text-muted"> · {{ m.dose }}{{ m.unit }}</span>
              </span>
              <Badge :variant="m.active ? 'success' : 'inactive'">
                {{ m.active ? t('reminders.active') : t('common.none') }}
              </Badge>
            </div>
          </div>
          <p v-else class="text-sm text-text-muted">{{ t('passport.noMedications') }}</p>
        </Card>

        <!-- Goals -->
        <Card>
          <h2 class="mb-4 text-base font-semibold text-text-primary">{{ t('passport.goals') }}</h2>
          <div v-if="data.goals.length" class="space-y-2">
            <div
              v-for="g in data.goals"
              :key="g.id"
              class="flex items-center justify-between rounded-md border border-divider p-2.5 text-sm"
            >
              <span class="text-text-primary">{{ g.title }}</span>
              <Badge variant="normal">{{ g.status }}</Badge>
            </div>
          </div>
          <p v-else class="text-sm text-text-muted">{{ t('passport.noGoals') }}</p>
        </Card>
      </div>
    </template>
  </div>
</template>
