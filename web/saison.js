// Das lokale Gerät entscheidet bei jedem Start neu, auch ohne Internet.
const DadflixIntro = {
  winter(date = new Date()) {
    const month = date.getMonth();
    return month === 11 || month === 0 || month === 1;
  },
  name(kids, winter = this.winter()) {
    return 'DADFLIX' + (kids ? '-Kids' : '') + (winter ? '-Winter' : '');
  }
};
