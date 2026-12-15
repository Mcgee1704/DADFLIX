// Check the device calendar on every start, including offline playback.
const DadflixIntro = {
  winter(date = new Date()) {
    const month = date.getMonth();
    return month === 11 || month === 0 || month === 1;
  },
  name(kids, winter = this.winter()) {
    return 'DADFLIX' + (kids ? '-Kids' : '') + (winter ? '-Winter' : '');
  }
};
