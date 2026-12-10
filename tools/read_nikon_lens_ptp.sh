#!/usr/bin/env bash
# 读取尼康相机镜头信息（PTP）——用 gphoto2
#
# 前提：
#   - Linux 或 WSL（USB 已通过 usbipd 挂进 WSL）
#   - sudo apt install gphoto2
#   - 相机 USB 模式设为 PTP（部分机型叫 MTP/PTP）
#
# 用法：
#   bash read_nikon_lens_ptp.sh            # 打印设备、摘要、镜头相关配置
#   bash read_nikon_lens_ptp.sh > out.txt  # 保存结果
set -u

if ! command -v gphoto2 >/dev/null 2>&1; then
  echo "找不到 gphoto2，请先安装：sudo apt install gphoto2" >&2
  exit 1
fi

echo "==== 1. 检测到的相机 ===="
gphoto2 --auto-detect

echo
echo "==== 2. 相机摘要（前 80 行）===="
gphoto2 --summary 2>&1 | sed -n '1,80p'

echo
echo "==== 3. 镜头/光圈/焦距相关配置项 ===="
KEYS=$(gphoto2 --list-config 2>/dev/null | grep -iE 'lens|focal|fnumber|d0e|d0d' || true)
echo "${KEYS:-（没有匹配到配置项）}"

echo
echo "==== 4. 逐个读取 ===="
for k in ${KEYS}; do
  echo "--- ${k}"
  gphoto2 --get-config "${k}" 2>&1 | sed -n '1,20p'
  echo
done

echo
echo "==== 5. 直接读 Nikon 私有属性（如果装了 ptpcam/libptp2）===="
# 0xD0E0 = Nikon Lens ID
# 0xD0E1 = Nikon Lens Sort
# 0xD0E2 = Nikon Lens Type
if command -v ptpcam >/dev/null 2>&1; then
  for p in 0xd0e0 0xd0e1 0xd0e2; do
    echo "--- property ${p}"
    ptpcam --show-property=${p} 2>&1
  done
else
  echo "（没有 ptpcam；如需直接读 0xD0E0/0xD0E2，可 sudo apt install libptp2）"
fi

echo
echo "==== 6. 全过程调试日志里的 Nikon 属性（可选，量大）===="
echo "需要时手动运行： gphoto2 --debug --summary 2>&1 | grep -iE '0xd0e|0xd0d|lens'"
