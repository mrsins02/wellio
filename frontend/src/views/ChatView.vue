<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue';
import { useQuery, useMutation, useQueryClient } from '@tanstack/vue-query';
import { useI18n } from 'vue-i18n';
import { Plus, Send, MessageSquare, Bot, Trash2, Menu } from 'lucide-vue-next';
import Button from '@/components/ui/Button.vue';
import Card from '@/components/ui/Card.vue';
import Avatar from '@/components/ui/Avatar.vue';
import EmptyState from '@/components/common/EmptyState.vue';
import Alert from '@/components/ui/Alert.vue';
import Spinner from '@/components/ui/Spinner.vue';
import { chatApi } from '@/api/chat';
import { isUnavailable } from '@/composables/useApiError';
import { useAuthStore } from '@/stores/auth';
import { renderMarkdown } from '@/utils/markdown';
import type { ChatMessage } from '@/types/api';

const { t } = useI18n();
const qc = useQueryClient();
const auth = useAuthStore();

const activeId = ref<string | null>(null);
const draft = ref('');
const listOpen = ref(false);
const messagesEl = ref<HTMLElement | null>(null);

const conversationsQuery = useQuery({
  queryKey: ['chat', 'list'],
  queryFn: () => chatApi.list(),
});
const chatUnavailable = computed(() => isUnavailable(conversationsQuery.error.value));

const conversationQuery = useQuery({
  queryKey: computed(() => ['chat', activeId.value]),
  queryFn: () => chatApi.get(activeId.value as string),
  enabled: computed(() => Boolean(activeId.value)),
});

const messages = computed<ChatMessage[]>(() => conversationQuery.data.value?.messages ?? []);

async function scrollToBottom() {
  await nextTick();
  if (messagesEl.value) messagesEl.value.scrollTop = messagesEl.value.scrollHeight;
}
watch(messages, scrollToBottom);

const createMutation = useMutation({
  mutationFn: (title?: string) => chatApi.create(title),
  onSuccess: (conv) => {
    activeId.value = conv.id;
    qc.invalidateQueries({ queryKey: ['chat', 'list'] });
  },
});

const sendMutation = useMutation({
  mutationFn: ({ id, content }: { id: string; content: string }) =>
    chatApi.sendMessage(id, content),
  onSuccess: () => {
    qc.invalidateQueries({ queryKey: ['chat', activeId.value] });
  },
});

const deleteMutation = useMutation({
  mutationFn: (id: string) => chatApi.remove(id),
  onSuccess: () => {
    activeId.value = null;
    qc.invalidateQueries({ queryKey: ['chat', 'list'] });
  },
});

async function send() {
  const content = draft.value.trim();
  if (!content) return;
  let id = activeId.value;
  if (!id) {
    const conv = await createMutation.mutateAsync(content.slice(0, 40));
    id = conv.id;
  }
  draft.value = '';
  await sendMutation.mutateAsync({ id, content });
}

function selectConversation(id: string) {
  activeId.value = id;
  listOpen.value = false;
}

const suggested = ['s1', 's2', 's3', 's4'] as const;
function useSuggestion(key: string) {
  draft.value = t(`chat.suggested.${key}`);
}
</script>

<template>
  <div class="flex h-[calc(100vh-8rem)] gap-4">
    <!-- Conversation list -->
    <Card
      :padded="false"
      class="hidden w-72 shrink-0 flex-col md:flex"
      :class="listOpen ? '!flex fixed inset-4 z-40 md:relative md:inset-auto' : ''"
    >
      <div class="flex items-center justify-between border-b border-divider p-3">
        <span class="text-sm font-semibold text-text-primary">{{ t('chat.conversations') }}</span>
        <Button size="sm" variant="ghost" :disabled="chatUnavailable" @click="createMutation.mutate(undefined)">
          <Plus class="h-4 w-4" />
        </Button>
      </div>
      <div class="flex-1 overflow-y-auto p-2">
        <div v-if="conversationsQuery.isLoading.value" class="p-3"><Spinner /></div>
        <p
          v-else-if="(conversationsQuery.data.value?.length ?? 0) === 0"
          class="px-3 py-6 text-center text-sm text-text-muted"
        >
          {{ t('chat.noConversations') }}
        </p>
        <button
          v-for="conv in conversationsQuery.data.value ?? []"
          :key="conv.id"
          :class="[
            'group flex w-full items-center gap-2 rounded-md px-3 py-2.5 text-start text-sm',
            activeId === conv.id ? 'bg-primary/15 text-primary' : 'text-text-secondary hover:bg-surface',
          ]"
          @click="selectConversation(conv.id)"
        >
          <MessageSquare class="h-4 w-4 shrink-0" />
          <span class="min-w-0 flex-1 truncate">{{ conv.title || 'Untitled' }}</span>
          <Trash2
            class="hidden h-4 w-4 text-critical group-hover:block"
            @click.stop="deleteMutation.mutate(conv.id)"
          />
        </button>
      </div>
    </Card>

    <!-- Thread -->
    <Card :padded="false" class="flex flex-1 flex-col">
      <div class="flex items-center gap-2 border-b border-divider p-3 md:hidden">
        <Button size="sm" variant="ghost" @click="listOpen = !listOpen">
          <Menu class="h-4 w-4" />
        </Button>
        <span class="text-sm font-semibold">{{ t('chat.title') }}</span>
      </div>

      <Alert v-if="chatUnavailable" variant="info" class="m-4" :title="t('chat.unavailable')">
        {{ t('chat.unavailableHint') }}
      </Alert>

      <div v-else ref="messagesEl" class="flex-1 overflow-y-auto p-4">
        <div v-if="!activeId || messages.length === 0" class="flex h-full flex-col items-center justify-center">
          <EmptyState :icon="Bot" :title="t('chat.empty')" :description="t('chat.emptyHint')" />
          <div class="mt-2 grid max-w-lg grid-cols-1 gap-2 sm:grid-cols-2">
            <button
              v-for="s in suggested"
              :key="s"
              class="rounded-md border border-border bg-surface px-3 py-2.5 text-start text-sm text-text-secondary hover:border-primary/60"
              @click="useSuggestion(s)"
            >
              {{ t(`chat.suggested.${s}`) }}
            </button>
          </div>
        </div>

        <div v-else class="space-y-4">
          <div
            v-for="msg in messages"
            :key="msg.id"
            :class="['flex gap-3', msg.role === 'user' ? 'flex-row-reverse' : '']"
          >
            <Avatar v-if="msg.role !== 'user'" name="AI" size="sm" />
            <Avatar v-else :name="auth.user?.full_name" size="sm" />
            <div
              :class="[
                'max-w-[75%] rounded-lg px-4 py-2.5 text-sm',
                msg.role === 'user'
                  ? 'bg-primary text-white'
                  : 'border border-border bg-surface text-text-primary',
              ]"
            >
              <div class="prose-chat" v-html="renderMarkdown(msg.content)" />
            </div>
          </div>
          <div v-if="sendMutation.isPending.value" class="flex items-center gap-3">
            <Avatar name="AI" size="sm" />
            <div class="flex gap-1 rounded-lg border border-border bg-surface px-4 py-3">
              <span class="typing-dot h-2 w-2 rounded-full bg-text-muted" />
              <span class="typing-dot h-2 w-2 rounded-full bg-text-muted" />
              <span class="typing-dot h-2 w-2 rounded-full bg-text-muted" />
            </div>
          </div>
        </div>
      </div>

      <!-- Composer -->
      <div class="border-t border-divider p-3">
        <form class="flex items-end gap-2" @submit.prevent="send">
          <textarea
            v-model="draft"
            rows="1"
            :placeholder="t('chat.placeholder')"
            :disabled="chatUnavailable"
            class="max-h-32 flex-1 resize-none rounded-md border border-border bg-surface px-3 py-2.5 text-sm text-text-primary placeholder:text-text-disabled focus:border-primary disabled:opacity-50"
            @keydown.enter.exact.prevent="send"
          />
          <Button
            type="submit"
            size="icon"
            :disabled="chatUnavailable || !draft.trim()"
            :loading="sendMutation.isPending.value"
          >
            <Send class="h-4 w-4" />
          </Button>
        </form>
      </div>
    </Card>
  </div>
</template>

<style scoped>
.prose-chat :deep(p) {
  margin: 0.25rem 0;
}
.prose-chat :deep(ul),
.prose-chat :deep(ol) {
  margin: 0.25rem 0;
  padding-inline-start: 1.25rem;
}
.prose-chat :deep(code) {
  background: rgba(0, 0, 0, 0.25);
  padding: 0 0.25rem;
  border-radius: 4px;
}
.prose-chat :deep(a) {
  color: var(--color-info);
  text-decoration: underline;
}
</style>
