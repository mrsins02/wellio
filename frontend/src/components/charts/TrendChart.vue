<script setup lang="ts">
import { computed } from 'vue';
import type { EChartsOption } from 'echarts';
import BaseChart from './BaseChart.vue';

const props = withDefaults(
  defineProps<{
    labels: string[];
    values: number[];
    unit?: string;
    color?: string;
    height?: string;
  }>(),
  { color: '#3B82F6', height: '280px' },
);

const option = computed<EChartsOption>(() => ({
  grid: { left: 44, right: 16, top: 24, bottom: 40 },
  tooltip: {
    trigger: 'axis',
    backgroundColor: '#1B2536',
    borderColor: '#334155',
    textStyle: { color: '#F8FAFC' },
    valueFormatter: (v) => `${v}${props.unit ? ' ' + props.unit : ''}`,
  },
  xAxis: {
    type: 'category',
    data: props.labels,
    axisLine: { lineStyle: { color: '#334155' } },
    axisLabel: { color: '#94A3B8', fontSize: 11 },
  },
  yAxis: {
    type: 'value',
    name: props.unit,
    nameTextStyle: { color: '#94A3B8' },
    splitLine: { lineStyle: { color: '#293548' } },
    axisLabel: { color: '#94A3B8', fontSize: 11 },
  },
  dataZoom: [{ type: 'inside' }],
  series: [
    {
      type: 'line',
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      data: props.values,
      lineStyle: { color: props.color, width: 2.5 },
      itemStyle: { color: props.color },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: props.color + '55' },
            { offset: 1, color: props.color + '00' },
          ],
        },
      },
    },
  ],
}));
</script>

<template>
  <BaseChart :option="option" :height="height" />
</template>
