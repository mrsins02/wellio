<script setup lang="ts">
import { computed, ref } from 'vue';
import { useQuery } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { Stethoscope, Star, ExternalLink, Search } from 'lucide-vue-next';
import Card from '@/components/ui/Card.vue';
import Button from '@/components/ui/Button.vue';
import Input from '@/components/ui/Input.vue';
import Select from '@/components/ui/Select.vue';
import Skeleton from '@/components/ui/Skeleton.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import PageHeader from '@/components/common/PageHeader.vue';
import { appointmentApi } from '@/api/appointment';
import { isUnavailable } from '@/composables/useApiError';

const { t } = useI18n();

const specialty = ref('');
const city = ref('');
const searched = ref(false);

const specialtiesQuery = useQuery({
  queryKey: ['appointments', 'specialties'],
  queryFn: () => appointmentApi.specialties(),
});

const specialtyOptions = computed(() =>
  (specialtiesQuery.data.value ?? []).map((s) => ({ value: s.slug ?? s.name, label: s.name })),
);

const searchQuery = useQuery({
  queryKey: computed(() => ['appointments', 'search', specialty.value, city.value]),
  queryFn: () => appointmentApi.search(specialty.value, city.value),
  enabled: computed(() => searched.value && !!specialty.value),
});
const degraded = computed(
  () => isUnavailable(searchQuery.error.value) || isUnavailable(specialtiesQuery.error.value),
);

function runSearch() {
  searched.value = true;
  searchQuery.refetch();
}
</script>

<template>
  <div>
    <PageHeader :title="t('appointments.title')" />

    <Card class="mb-6">
      <div class="grid gap-4 sm:grid-cols-3">
        <Select
          v-model="specialty"
          :label="t('appointments.specialty')"
          :options="specialtyOptions"
          :placeholder="t('appointments.selectSpecialty')"
        />
        <Input v-model="city" :label="t('appointments.city')" />
        <div class="flex items-end">
          <Button block :disabled="!specialty" @click="runSearch">
            <Search class="h-4 w-4" />{{ t('appointments.searchBtn') }}
          </Button>
        </div>
      </div>
    </Card>

    <div v-if="searched && searchQuery.isFetching.value" class="space-y-3">
      <Skeleton height="88px" /><Skeleton height="88px" />
    </div>

    <EmptyState
      v-else-if="!searched || degraded || (searchQuery.data.value?.length ?? 0) === 0"
      :icon="Stethoscope"
      :title="!searched ? t('appointments.emptyHint') : t('appointments.empty')"
      :description="searched ? t('appointments.emptyHint') : undefined"
    />

    <div v-else class="grid gap-4 md:grid-cols-2">
      <Card v-for="doc in searchQuery.data.value" :key="doc.id" :padded="false" class="p-4">
        <div class="flex items-start gap-3">
          <div class="flex h-12 w-12 items-center justify-center rounded-full bg-secondary/15 text-secondary">
            <Stethoscope class="h-6 w-6" />
          </div>
          <div class="min-w-0 flex-1">
            <div class="flex items-center justify-between gap-2">
              <h3 class="font-semibold text-text-primary">{{ doc.name }}</h3>
              <span v-if="doc.rating" class="flex items-center gap-1 text-sm text-warning">
                <Star class="h-4 w-4 fill-current" />{{ doc.rating.toFixed(1) }}
              </span>
            </div>
            <p v-if="doc.specialty" class="text-sm text-text-secondary">{{ doc.specialty }}</p>
            <p class="text-xs text-text-muted">
              <span v-if="doc.clinic">{{ doc.clinic }}</span>
              <span v-if="doc.city"> · {{ doc.city }}</span>
            </p>
            <a
              v-if="doc.profile_url"
              :href="doc.profile_url"
              target="_blank"
              rel="noopener noreferrer"
              class="mt-2 inline-flex items-center gap-1 text-sm text-primary hover:underline"
            >
              {{ t('appointments.openProfile') }}<ExternalLink class="h-3 w-3" />
            </a>
          </div>
        </div>
      </Card>
    </div>
  </div>
</template>
