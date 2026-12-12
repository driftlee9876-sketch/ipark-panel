# IPARK Panel

Home Assistant에서 [BESTIN](https://github.com/dlxmax/ha-bestin-fork) 기기를 한 화면에 모아 쓰는 비공식 대시보드입니다. HACS 통합 구성요소로 설치하면 카드가 자동 등록됩니다. 별도 계정이나 월패드 비밀번호를 입력하지 않습니다.

## 설치

1. 기기 제어를 위해 기존 BESTIN을 유지하세요. 처음 설치한다면 위 링크에서 스마트홈 2.0 설정 안내를 확인하세요.
2. [HACS에서 IPARK Panel 추가](https://my.home-assistant.io/redirect/hacs_repository/?owner=driftlee9876-sketch&repository=ipark-panel&category=integration)를 누르세요. 직접 추가하려면 HACS → ⋮ → 사용자 지정 저장소에 아래 주소를 넣고 **통합 구성요소**를 선택하세요.

   https://github.com/driftlee9876-sketch/ipark-panel

3. IPARK Panel을 다운로드하고 Home Assistant를 재시작하세요.
4. 설정 → 기기 및 서비스 → 통합 구성요소 추가 → IPARK Panel을 선택하고 제출하세요.
5. 화면을 새로고침하고 대시보드 편집 → 카드 추가 → IPARK Panel을 선택하세요. 선택 사항으로 카드 편집에서 공식 앱을 실행할 Android 기기를 지정하세요.

이전 수동 버전 사용자는 대시보드 리소스에서 기존 /local/ipark-panel.js 등록을 제거하고 브라우저를 새로고침하세요. 기존 카드 설정은 유지할 수 있습니다. 제거 시에는 통합 삭제 후 재시작하세요.

## 기능과 제한

- BESTIN에서 제공하는 조명, 난방, 환기, 에너지, 외출 설정 및 차량 입출차를 표시합니다. 이름으로 분류하므로 단지나 설정에 따라 누락될 수 있습니다. 외출 해제는 월패드에서 하세요.
- 엘리베이터 방향을 누르고 확인하면 실제 호출됩니다. 버튼 이름과 대상을 확인하세요.
- 공동현관, 방문자, 택배, 커뮤니티, 관리사무소의 공식 앱 버튼은 지정한 기기에서 스마트홈 2.0을 실행합니다. 해당 메뉴 선택과 문 열기는 앱에서 직접 합니다. 자동 개방이나 출입 인증 기능은 없습니다.
- Android에 스마트홈 2.0과 Home Assistant Companion이 필요합니다. [앱 실행 권한](https://companion.home-assistant.io/docs/notifications/notification-commands/#launch-app)을 허용하세요. 신뢰하는 사용자만 접근할 수 있는 대시보드에서 사용하세요.
- 날씨는 Home Assistant의 weather 항목을 사용합니다. 관리사무소 번호를 지정하면 전화 앱을 엽니다.
- 모의 데이터로 검사한 버전입니다. 실제 기기 호환성은 환경에 따라 다릅니다.

## 선택 설정

카드 코드 편집기에서 필요한 항목만 추가하세요. 예시 ID는 실제 ID로 교체하세요. 여러 세대가 연결돼 있으면 entry_id로 자동 분류할 통합 항목을 지정하세요. groups에 지정한 항목은 자동 분류보다 우선하며 entry_id와 무관합니다.

~~~yaml
type: custom:ipark-panel
title: 우리 집
weather: weather.home
tablet_notify: notify.mobile_app_example
groups:
  E/V:
    - button.example_elevator_down
  제어:
    - light.example_room
  에너지:
    - sensor.example_energy
  자동차:
    - event.example_car
~~~
